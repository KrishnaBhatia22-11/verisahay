"""Application logic. Must not import FastAPI: an MCP server will reuse this module."""

from collections.abc import Iterable, Mapping
from typing import Any
from uuid import uuid4

from app.contacts import ALL_CONTACTS, BY_INCIDENT
from app.schemas import ContactsResponse, ErrorDetail, ErrorResponse, IncidentType

MODE = "mock"
SCHEMA_VERSION = "1.0"
SUPPORTED_STATES = {"haryana": "Haryana"}


def health() -> dict[str, str]:
    return {"status": "ok", "mode": MODE, "schema_version": SCHEMA_VERSION}


def find_contacts(
    state: str | None = None, incident_type: IncidentType | None = None
) -> ContactsResponse:
    """Every state gets the national contacts; there are no state-level contacts yet."""
    state = (state or "").strip() or None
    supported = SUPPORTED_STATES.get(state.lower()) if state else None
    return ContactsResponse(
        state=supported or state,
        state_supported=supported is not None,
        incident_type=incident_type,
        contacts=ALL_CONTACTS if incident_type is None else BY_INCIDENT[incident_type],
    )


def _field_name(error: Mapping[str, Any]) -> str:
    # The name of an unknown field was typed by the user, so it must not be repeated.
    if error["type"] == "extra_forbidden":
        return "unknown field"
    # loc looks like ("query", "type") or ("body", "message"); numbers are positions.
    names = [part for part in error["loc"][1:] if isinstance(part, str)]
    return names[0] if names else "body"


def invalid_request(errors: Iterable[Mapping[str, Any]]) -> ErrorResponse:
    """Build the error reply from field names only, never from the submitted values."""
    fields = dict.fromkeys(_field_name(error) for error in errors)
    return ErrorResponse(
        error=ErrorDetail(
            code="invalid_request",
            message="Missing or invalid: " + ", ".join(fields),
            trace_id=uuid4().hex,
        )
    )