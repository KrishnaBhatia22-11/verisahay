"""HTTP layer. Logic belongs in app/core.py."""

from typing import Annotated

from fastapi import FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import core
from app.schemas import ContactsResponse, ErrorResponse, IncidentType


async def handle_invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
    # FastAPI's default reply repeats the submitted values, so it is replaced here.
    return JSONResponse(status_code=422, content=core.invalid_request(exc.errors()).model_dump())


def add_error_handlers(target: FastAPI) -> None:
    target.add_exception_handler(RequestValidationError, handle_invalid_request)


app = FastAPI(title="VeriSahay Incident Agent", version=core.SCHEMA_VERSION)
add_error_handlers(app)


@app.get("/v1/health")
def get_health() -> dict[str, str]:
    return core.health()


@app.get("/v1/contacts", responses={422: {"model": ErrorResponse}})
def get_contacts(
    state: str | None = None,
    incident_type: Annotated[IncidentType | None, Query(alias="type")] = None,
) -> ContactsResponse:
    return core.find_contacts(state, incident_type)