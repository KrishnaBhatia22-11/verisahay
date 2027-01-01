"""HTTP layer. Logic belongs in app/core.py."""

import asyncio
import contextlib
import logging
import os
import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import ai, core, page, settings
from app.limits import Limits, RateLimiter
from app.middleware import (
    TRACE_HEADER,
    CrashGuard,
    TraceAndLog,
    configure_logging,
    error_reply,
    trace_id_of,
)
from app.schemas import (
    ChatRequest,
    ChatResponse,
    ContactsResponse,
    ErrorResponse,
    IncidentType,
    StateName,
    TriageResponse,
)

DEFAULT_ORIGINS = ["http://localhost:3000", "http://localhost:5173"]
SLOW_SECONDS = 5
RETRY_AFTER_SECONDS = 5
PURGE_SECONDS = 60
LIMITER = RateLimiter()
logger = logging.getLogger("verisahay")


def allowed_origins(setting: str | None) -> list[str]:
    """Read ALLOWED_ORIGINS, such as "https://a.example,http://localhost:3000"."""
    if not setting or not setting.strip():
        return DEFAULT_ORIGINS
    origins = [part.strip().removesuffix("/") for part in setting.split(",") if part.strip()]
    if not all(re.fullmatch(r"https?://[A-Za-z0-9.-]+(:\d+)?", origin) for origin in origins):
        raise ValueError("ALLOWED_ORIGINS must list full origins, such as https://a.example")
    return origins


def origins_or_default(setting: str | None) -> tuple[list[str], list[str]]:
    """The origins, and the name of the setting if it was wrong. Then only local pages may call the API."""
    try:
        return allowed_origins(setting), []
    except ValueError:
        return DEFAULT_ORIGINS, ["ALLOWED_ORIGINS"]


async def handle_invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
    # FastAPI's default reply repeats the submitted values, so it is replaced here.
    error = core.invalid_request(exc.errors(), trace_id_of(request.scope))
    return JSONResponse(status_code=422, content=error.model_dump())


async def handle_http_error(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    return error_reply(request.scope, exc.status_code, exc.headers)


def add_error_handlers(target: FastAPI) -> None:
    target.add_exception_handler(RequestValidationError, handle_invalid_request)
    target.add_exception_handler(StarletteHTTPException, handle_http_error)


async def _delete_expired_sessions() -> None:
    while True:
        await asyncio.sleep(PURGE_SECONDS)
        try:
            await asyncio.to_thread(core.SESSIONS.purge)
        except Exception as error:
            logger.error("store=failed action=purge error=%s", type(error).__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    for name in [*settings.WRONG, *WRONG_ORIGINS]:
        logger.warning("setting=%s is wrong, a safe value is used", name)
    if core.SETTINGS.use_ai:
        logger.info("ai=%s", "on" if core.AI else "off, only the rules answer")
    task = asyncio.create_task(_delete_expired_sessions())
    async with CONNECTOR.running() if CONNECTOR else contextlib.nullcontext():
        yield
    task.cancel()


configure_logging()
ORIGINS, WRONG_ORIGINS = origins_or_default(os.environ.get("ALLOWED_ORIGINS"))
app = FastAPI(title="VeriSahay Incident Agent", version=core.SCHEMA_VERSION, lifespan=lifespan)
add_error_handlers(app)
# The last one added is the outermost: TraceAndLog > CORSMiddleware > CrashGuard > Limits > routes.
app.add_middleware(Limits, limiter=LIMITER)
app.add_middleware(CrashGuard)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ORIGINS,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", TRACE_HEADER, "X-Mock-Scenario"],
    expose_headers=[TRACE_HEADER, "Retry-After"],
)
app.add_middleware(TraceAndLog)

core.AI = ai.connect(core.SETTINGS)
if core.SETTINGS.serve_page:
    page.add_page(app)
CONNECTOR = None
if core.SETTINGS.mcp_key:
    from app import mcp_server  # loads the mcp package, so only if it is needed

    CONNECTOR = mcp_server.add_connector(app, core.SETTINGS.mcp_key)

ERRORS = {422: {"model": ErrorResponse}, 500: {"model": ErrorResponse}}
LIMITED = {413: {"model": ErrorResponse}, 429: {"model": ErrorResponse}, **ERRORS}


async def mock_scenario(
    x_mock_scenario: Annotated[
        Literal["fallback", "slow", "rate_limited", "server_error"] | None,
        Header(description="Test modes for the frontend. Ignored unless mode is mock."),
    ] = None,
) -> str | None:
    if core.MODE != "mock":
        return None
    if x_mock_scenario == "slow":
        await asyncio.sleep(SLOW_SECONDS)  # waits without holding a worker thread
    if x_mock_scenario == "rate_limited":
        raise HTTPException(429, headers={"Retry-After": str(RETRY_AFTER_SECONDS)})
    if x_mock_scenario == "server_error":
        raise RuntimeError("Requested by X-Mock-Scenario")
    return x_mock_scenario


@app.get("/v1/health")
def get_health() -> dict[str, str | bool]:
    return core.health()


@app.get("/v1/contacts", responses=ERRORS)
def get_contacts(
    state: StateName | None = None,
    incident_type: Annotated[IncidentType | None, Query(alias="type")] = None,
) -> ContactsResponse:
    return core.find_contacts(state, incident_type)


@app.post("/v1/triage", responses=LIMITED)
def post_triage(request: ChatRequest) -> TriageResponse:
    return core.triage(request)


@app.post("/v1/chat", responses=LIMITED)
def post_chat(
    request: ChatRequest, scenario: Annotated[str | None, Depends(mock_scenario)]
) -> ChatResponse:
    return core.chat(request, fallback=scenario == "fallback")


@app.delete("/v1/sessions/{session_id}", status_code=204, responses=LIMITED)
def delete_session(session_id: str) -> None:
    core.delete_session(session_id)
