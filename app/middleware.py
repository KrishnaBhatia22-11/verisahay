"""Trace IDs, crash handling and the only request log. HTTP code, like app/main.py."""

import logging
import re
import time
import traceback
from pathlib import Path
from uuid import uuid4

from fastapi.responses import JSONResponse
from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app import core

TRACE_HEADER = "X-Trace-Id"
_VALID_TRACE_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
_METHODS = {"GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"}

logger = logging.getLogger("verisahay")
crash_logger = logging.getLogger("verisahay.crash")
APP_DIR = Path(__file__).resolve().parent


def configure_logging() -> None:
    """Replace uvicorn's access log, which records full URLs, with our own short line."""
    access = logging.getLogger("uvicorn.access")
    access.handlers.clear()
    access.propagate = False
    access.disabled = True

    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
        logger.addHandler(handler)


def trace_id_of(scope: Scope) -> str:
    """The ID of this request. Creates one if TraceAndLog is not installed."""
    return scope.setdefault("state", {}).setdefault("trace_id", uuid4().hex)


def error_reply(scope: Scope, status: int, headers: dict[str, str] | None = None) -> JSONResponse:
    content = core.error_for_status(status, trace_id_of(scope)).model_dump()
    return JSONResponse(status_code=status, content=content, headers=headers)


def _where(exc: BaseException) -> str:
    """File and line of the last frame inside app/. Reads no message, argument or variable."""
    place = "unknown"
    for frame, line in traceback.walk_tb(exc.__traceback__):
        path = Path(frame.f_code.co_filename)
        if path.is_relative_to(APP_DIR):
            place = f"app/{path.relative_to(APP_DIR).as_posix()}:{line}"
    return place


class ResponseInterrupted(Exception):
    """A crash after the response had started. Carries no details on purpose."""


class CrashGuard:
    """Turn a crash into our 500 reply.

    It must sit inside CORSMiddleware, so that the browser may read the reply. Only the error type
    and place are logged. The exception itself is dropped here, because its text can contain what
    the user typed.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        started = False

        async def watch(message: Message) -> None:
            nonlocal started
            started = started or message["type"] == "http.response.start"
            await send(message)

        crashed = False
        try:
            await self.app(scope, receive, watch)
        except Exception as exc:
            crashed = True
            crash_logger.error(
                "trace_id=%s error=%s at=%s", trace_id_of(scope), type(exc).__name__, _where(exc)
            )
        # Outside the except block, so that a new error is not chained to the dropped one.
        if crashed and started:
            raise ResponseInterrupted
        if crashed:
            await error_reply(scope, 500)(scope, receive, send)


class TraceAndLog:
    """Outermost layer: put a trace ID on every response and log one line without user input."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "lifespan":
            # uvicorn may set up its logging after this app was imported, so repeat it at startup.
            configure_logging()
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        given = Headers(scope=scope).get(TRACE_HEADER, "")
        trace_id = given if _VALID_TRACE_ID.fullmatch(given) else uuid4().hex
        scope.setdefault("state", {})["trace_id"] = trace_id
        start = time.perf_counter()
        status = 0  # stays 0 if the client left before a response

        async def add_trace_id(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                MutableHeaders(scope=message)[TRACE_HEADER] = trace_id
            await send(message)

        try:
            await self.app(scope, receive, add_trace_id)
        finally:
            # The path, the query and even the method are typed by the client, so only known
            # values are logged. The route is the template, such as /v1/sessions/{session_id}.
            logger.info(
                "trace_id=%s method=%s route=%s status=%s ms=%d",
                trace_id,
                scope["method"] if scope["method"] in _METHODS else "OTHER",
                getattr(scope.get("route"), "path", "unmatched"),
                status,
                (time.perf_counter() - start) * 1000,
            )
