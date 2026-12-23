"""Application logic. Must not import FastAPI: an MCP server will reuse this module."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from app import rules
from app.contacts import ALL_CONTACTS, BY_INCIDENT, CHILD_ABUSE, EMERGENCY, SELF_HARM
from app.replies import (
    BLEEDING_STEP,
    CALL_NOW,
    NOTICE,
    REPLIES,
    REPLIES_WITH_BLEEDING_STEP,
    STUCK_STEP,
    ReplyKey,
)
from app.schemas import (
    ChatRequest,
    ChatResponse,
    Contact,
    ContactsResponse,
    ErrorDetail,
    ErrorResponse,
    IncidentType,
    Language,
    Stage,
    Step,
    TriageResponse,
    Urgency,
)
from app.sessions import Session, SessionStore

MODE = "mock"
SCHEMA_VERSION = "1.0"
SUPPORTED_STATES = {"haryana": "Haryana"}
SESSIONS = SessionStore()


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


@dataclass(frozen=True)
class Assessment:
    language: Language
    urgency: Urgency
    stage: Stage
    reply_key: ReplyKey
    session: Session  # the labels to keep


def _is_small_cut(request: ChatRequest, before: Session) -> bool:
    """Only when nothing else is going on. If unsure, the bleeding counts as critical."""
    return (
        request.incident_type in (None, "unknown", "medical_emergency")
        and before.incident_type in ("unknown", "medical_emergency", "cyber_fraud")
        and not before.danger_signs
        and rules.small_cut(request.message, in_session=before.small_cut)
    )


def _incident_type(
    request: ChatRequest, before: IncidentType, small_cut: bool
) -> IncidentType:
    if request.incident_type not in (None, "unknown"):
        return request.incident_type
    # A follow-up can move to a more specific incident, never back: an accident stays an accident.
    found = "medical_emergency" if small_cut else rules.detect_incident(request.message)
    return max(before, found, key=rules.INCIDENT_RANK.__getitem__)


def _urgency_and_stage(
    message: str, incident_type: IncidentType, critical: bool
) -> tuple[Urgency, Stage]:
    if critical:
        return "critical", "right_now"
    age = rules.incident_age(message)
    stage: Stage = {"now": "right_now", "day": "next_24_hours"}.get(age, "next_weeks")
    # Abuse at home tends to repeat, so an old date does not make it "normal".
    old_and_known = age == "weeks" and incident_type not in ("unknown", "domestic_violence")
    return ("normal" if old_and_known else "urgent"), stage


def _reply_key(message: str, session: Session) -> ReplyKey:
    if "self-harm" in session.danger_signs:
        return "self_harm"
    if rules.wants_to_harm(message):
        return "refusal_harm"
    if rules.wants_to_evade(message):
        return "refusal"
    if rules.CHILD_ABUSE in session.danger_signs:
        return "child_abuse"
    if session.small_cut:
        return "minor_cut"
    if session.incident_type == "cyber_fraud" and session.danger_signs:
        # The fraud reply starts with the fraud helpline, but bodily danger needs EMERGENCY first.
        return rules.incident_from_signs(list(session.danger_signs))
    return session.incident_type


def _assess(request: ChatRequest, before: Session) -> Assessment:
    small_cut = _is_small_cut(request, before)
    new_signs = [] if small_cut else rules.danger_signs(request.message, before.small_cut)
    signs = dict.fromkeys([*before.danger_signs, *new_signs])
    incident_type = _incident_type(request, before.incident_type, small_cut)
    session = Session(
        incident_type=incident_type,
        danger_signs=tuple(signs),
        discreet=before.discreet
        or incident_type == "domestic_violence"
        or rules.CHILD_ABUSE in signs,
        small_cut=small_cut,
        stuck=before.stuck or rules.something_stuck(request.message, before.small_cut),
    )
    urgency, stage = _urgency_and_stage(request.message, incident_type, critical=bool(signs))
    if small_cut:
        urgency = "urgent"  # even when it is old
    return Assessment(
        language=request.language or rules.detect_language(request.message),
        urgency=urgency,
        stage=stage,
        reply_key=_reply_key(request.message, session),
        session=session,
    )


def _contacts(result: Assessment) -> list[Contact]:
    if result.reply_key == "self_harm":
        return SELF_HARM
    if result.reply_key == "child_abuse":
        return CHILD_ABUSE
    incident_type = result.session.incident_type
    refused = result.reply_key in ("refusal", "refusal_harm")
    if refused and incident_type != "domestic_violence":
        # A victim keeps their helplines. Only the reply text is a refusal.
        if rules.CHILD_ABUSE in result.session.danger_signs:
            return CHILD_ABUSE
        if incident_type != "violence":
            return [EMERGENCY]
    contacts = BY_INCIDENT[incident_type]
    if result.urgency == "critical":
        return [EMERGENCY, *(contact for contact in contacts if contact != EMERGENCY)]
    return contacts


def _steps(result: Assessment) -> list[Step]:
    texts = list(REPLIES[result.reply_key][result.language].steps)
    bleeding = "bleeding" in result.session.danger_signs
    if bleeding and result.reply_key not in REPLIES_WITH_BLEEDING_STEP:
        call_step = next(i for i, text in enumerate(texts) if EMERGENCY.number in text)
        step = STUCK_STEP if result.session.stuck else BLEEDING_STEP
        texts.insert(call_step + 1, step[result.language])
    return [Step(order=order, text=text) for order, text in enumerate(texts, start=1)]


def triage(request: ChatRequest) -> TriageResponse:
    """Instant urgency. Updates a session that exists, but never creates one."""
    with SESSIONS.lock:
        before = SESSIONS.get(request.session_id)
        result = _assess(request, before or Session())
        if before and request.session_id:
            SESSIONS.save(request.session_id, result.session)
    # Critical fraud and the special replies use the default sentence. Abuse at home always keeps
    # its own, because calling right now may not be safe.
    at_home = result.session.incident_type == "domestic_violence"
    key = "domestic_violence" if at_home else result.reply_key
    call_now = CALL_NOW.get(key, CALL_NOW["default"])
    return TriageResponse(
        mode=MODE,
        language=result.language,
        urgency=result.urgency,
        danger_signs=list(result.session.danger_signs),
        emergency_card=EMERGENCY,
        call_now=call_now[result.language],
        notice=NOTICE[result.language],
    )


def chat(request: ChatRequest, fallback: bool = False) -> ChatResponse:
    """fallback marks the reply as the fixed steps used when the AI fails. In the mock they are
    always the same steps."""
    with SESSIONS.lock:
        before = SESSIONS.get(request.session_id)
        # An unknown or expired ID still gets help, under a new ID.
        session_id = request.session_id if before and request.session_id else uuid4().hex
        result = _assess(request, before or Session())
        SESSIONS.save(session_id, result.session)
    reply = REPLIES[result.reply_key][result.language]
    return ChatResponse(
        session_id=session_id,
        mode=MODE,
        language=result.language,
        incident_type=result.session.incident_type,
        user_role="unknown",  # the mock does not work out who is writing
        urgency=result.urgency,
        stage=result.stage,
        reply=reply.text,
        steps=_steps(result),
        contacts=_contacts(result),
        next_question=reply.question,
        sources=[],  # no reviewed guide exists yet, so none is claimed
        discreet_mode=result.session.discreet,
        fallback_used=fallback,
        notice=NOTICE[result.language],
    )


def delete_session(session_id: str) -> None:
    SESSIONS.delete(session_id)


def _field_name(error: Mapping[str, Any]) -> str:
    # The name of an unknown field was typed by the user, so it must not be repeated.
    if error["type"] == "extra_forbidden":
        return "unknown field"
    # loc looks like ("query", "type") or ("body", "message"); numbers are positions.
    names = [part for part in error["loc"][1:] if isinstance(part, str)]
    return names[0] if names else "body"


def _error(code: str, message: str, trace_id: str) -> ErrorResponse:
    return ErrorResponse(error=ErrorDetail(code=code, message=message, trace_id=trace_id))


def error_for_status(status: int, trace_id: str) -> ErrorResponse:
    """A fixed message for each status, so nothing the user typed can appear in it."""
    if status >= 500:
        emergency = f"If this is an emergency, call {EMERGENCY.number}."
        return _error("server_error", f"Something went wrong. {emergency}", trace_id)
    code, message = {
        400: ("bad_request", "The request could not be read."),
        404: ("not_found", "This address does not exist."),
        405: ("method_not_allowed", "This method is not allowed here."),
        429: ("rate_limited", "Too many requests. Please wait and try again."),
    }.get(status, ("request_failed", "The request could not be completed."))
    return _error(code, message, trace_id)


def invalid_request(errors: Iterable[Mapping[str, Any]], trace_id: str) -> ErrorResponse:
    """Build the error reply from field names only, never from the submitted values."""
    fields = dict.fromkeys(_field_name(error) for error in errors)
    return _error("invalid_request", "Missing or invalid: " + ", ".join(fields), trace_id)
