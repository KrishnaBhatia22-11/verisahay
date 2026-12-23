"""Application logic. Must not import FastAPI: an MCP server will reuse this module."""

import logging
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date
from typing import Any
from uuid import uuid4

from app import feelings, questions, rules, settings, sources, vehicles
from app.contacts import (
    ALL_CONTACTS,
    BY_INCIDENT,
    CHILD_ABUSE,
    EMERGENCY,
    EMOTIONAL_SUPPORT,
    MENTAL_HEALTH,
    SELF_HARM,
    UNKNOWN,
)
from app.people import Who, who_needs_help
from app.questions import Answer, Question
from app.replies import (
    BLEEDING_STEP,
    CALL_NOW,
    LOW_MOOD_STEP,
    NOTICE,
    ON_PHONE_QUESTION,
    PRESS_STEP,
    REPLIES,
    REPLIES_WITH_BLEEDING_STEP,
    ROAD_SELF_STEP,
    STUCK_QUESTION,
    STUCK_STEP,
    ReplyKey,
)
from app.schemas import (
    MAX_MESSAGE_LENGTH,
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
from app.sessions import Session
from app.store import open_store
from app.text import clean, expand

MODE = "mock"
SCHEMA_VERSION = "1.0"
SUPPORTED_STATES = {"haryana": "Haryana"}
SETTINGS = settings.CURRENT
SESSIONS = open_store(SETTINGS.session_db, SETTINGS.max_sessions)
logger = logging.getLogger("verisahay")


def _load(session_id: str | None) -> Session | None:
    """The session, or None. A store that fails must never stop the help."""
    try:
        return SESSIONS.get(session_id)
    except Exception as error:
        logger.error("store=failed action=get error=%s", type(error).__name__)
        return None


def _save(session_id: str, session: Session) -> None:
    try:
        SESSIONS.save(session_id, session)
    except Exception as error:
        logger.error("store=failed action=save error=%s", type(error).__name__)


def _today() -> date:
    return date.today()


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
        contacts=sources.usable(
            ALL_CONTACTS if incident_type is None else BY_INCIDENT[incident_type]
        ),
    )


@dataclass(frozen=True)
class Assessment:
    language: Language
    urgency: Urgency
    stage: Stage
    reply_key: ReplyKey
    session: Session  # the labels to keep
    # Set when the guide has no review and REQUIRE_REVIEW is on. The emergency reply is shown instead.
    only_emergency_reply: bool = False


def _is_small_cut(request: ChatRequest, before: Session) -> bool:
    """Only when nothing else is going on. If unsure, the bleeding counts as critical."""
    return (
        request.incident_type in (None, "unknown", "medical_emergency")
        and before.incident_type in ("unknown", "medical_emergency", "cyber_fraud")
        and not before.danger_signs
        and rules.small_cut(request.message, in_session=before.small_cut)
    )


def _incident_type(
    request: ChatRequest, before: IncidentType, small_cut: bool, damage: bool
) -> IncidentType:
    if request.incident_type not in (None, "unknown"):
        return request.incident_type
    # A follow-up can move to a more specific incident, never back: an accident stays an accident.
    if small_cut:
        found: IncidentType = "medical_emergency"
    elif damage:
        found = "road_accident"
    elif _feeling(request.message):
        found = "unknown"  # "mental illness" is not a body problem
    else:
        found = rules.detect_incident(request.message)
    return max(before, found, key=rules.INCIDENT_RANK.__getitem__)


# These signs say nothing about who is hurt.
_NOT_ABOUT_A_BODY = {"weapon", "break-in", "being followed", "fire", "gas leak", "fallen electric wire", "self-harm"}
NOT_SAFE = "not safe"  # the user said no when asked if they are safe
_NOT_AWAKE = {"unconscious", "not breathing", "no heartbeat"}


def _feeling(message: str) -> str | None:
    """A feeling, only if the message names no other problem."""
    text = expand(clean(message))
    if rules.detect_incident(feelings.without_mind_words(text)) != "unknown":
        return None
    return feelings.feeling(text)


def _support(message: str, before: Session) -> str:
    if who := _feeling(message):
        return "emotional_support_other" if who == "other" else "emotional_support"
    return "sharing" if feelings.wants_to_share(expand(clean(message))) else before.support


def _who(message: str, new_signs: list[str], before: Session) -> Who:
    signs = [
        (sign, pattern)
        for sign in new_signs
        if sign in rules.ALL_SIGNS and sign not in _NOT_ABOUT_A_BODY
        for pattern in rules.patterns_for(sign)
    ]
    who = who_needs_help(clean(message), signs)
    tells_more = (
        signs
        or before == Session()
        or rules.detect_incident(message) != "unknown"
        or vehicles.says_hurt(clean(message))
    )
    if tells_more and who != "unclear":
        return who
    # "What should I do?" does not mean that the user is hurt, but "my father" is clear.
    return "other" if before.who == "unclear" and who == "other" else before.who


def _answers(message: str, before: Session) -> dict[Question, Answer]:
    """The clear answers in this message. Anything unclear is left out."""
    text = clean(message)
    to_read: set[Question] = {before.pending} if before.pending else set()
    if before.small_cut:
        # Without the question before it, only a full sentence such as "nothing is stuck" counts.
        for question in ("heavy_bleeding", "object_stuck"):
            if question != before.pending and len(text.split()) > 1:
                to_read.add(question)
    if before.damage or vehicles.says_nobody_hurt(text):
        to_read.add("anyone_hurt")
    found = {question: questions.read_answer(question, text) for question in to_read}
    if "feeling_safe" in before.asked and questions.says_not_safe(text):
        found["feeling_safe"] = "no"  # also after an earlier yes
    if questions.names_a_time(text) and "cyber_fraud" in (
        before.incident_type,
        rules.detect_incident(message),
    ):
        found["money_time"] = "yes"
    return {question: answer for question, answer in found.items() if answer != "unclear"}


def _signs_from_answers(answers: dict[Question, Answer]) -> list[str]:
    signs = []
    if answers.get("awake") == "no":
        signs.append("unconscious")
    if answers.get("heavy_bleeding") == "yes" or answers.get("object_stuck") == "yes":
        signs.append("bleeding")
    if any(answers.get(question) == "no" for question in questions.ABOUT_SAFETY):
        signs.append(NOT_SAFE)
    return signs


def _only_damage(
    request: ChatRequest, before: Session, signs: Iterable[str], answers: dict[Question, Answer]
) -> bool:
    """Only a vehicle is damaged. If it is unclear whether someone is hurt, this is False."""
    if any(signs) or request.incident_type not in (None, "unknown", "road_accident"):
        return False
    if before.incident_type != "unknown" and not before.damage:
        return False
    text = clean(request.message)
    if vehicles.only_damage(text):
        return True
    if not before.damage or answers.get("anyone_hurt") == "yes":
        return False
    if rules.detect_incident(request.message) != "unknown":
        return False
    nobody_hurt = "anyone_hurt" in answers or "anyone_hurt" in before.answered
    return nobody_hurt or vehicles.is_chatter(text)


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
        key = rules.incident_from_signs(list(session.danger_signs))
    else:
        key = session.incident_type
    if session.damage:
        return "road_damage"
    if key == "unknown" and session.danger_signs == (NOT_SAFE,):
        return "self_harm"
    if key == "unknown" and not session.danger_signs and session.support:
        return session.support
    if key == "medical_emergency":
        return _MEDICAL_REPLY[session.who]
    return key


_MEDICAL_REPLY: dict[Who, ReplyKey] = {
    "self": "medical_self",
    "other": "medical_emergency",
    "unclear": "medical_unclear",
}


def _assess(request: ChatRequest, before: Session) -> Assessment:
    small_cut = _is_small_cut(request, before)
    new_signs = [] if small_cut else rules.danger_signs(request.message, before.small_cut)
    answers = _answers(request.message, before)
    signs = dict.fromkeys([*before.danger_signs, *new_signs, *_signs_from_answers(answers)])
    damage = _only_damage(request, before, signs, answers)
    incident_type = _incident_type(request, before.incident_type, small_cut, damage)
    answered = before.answered | set(answers)
    if _NOT_AWAKE & set(new_signs):
        answered |= {"awake"}  # the user has just told us
    session = Session(
        incident_type=incident_type,
        danger_signs=tuple(signs),
        discreet=before.discreet
        or incident_type == "domestic_violence"
        or rules.CHILD_ABUSE in signs,
        small_cut=small_cut,
        stuck=before.stuck
        or answers.get("object_stuck") == "yes"
        or rules.something_stuck(request.message, before.small_cut),
        who=_who(request.message, new_signs, before),
        damage=damage,
        support=_support(request.message, before),
        pending=before.pending,
        asked=before.asked,
        answered=answered,
    )
    urgency, stage = _urgency_and_stage(request.message, incident_type, critical=bool(signs))
    if small_cut or (urgency == "normal" and rules.says_strange(request.message)):
        urgency = "urgent"  # even when it is old
    reply_key = _reply_key(request.message, session)
    return Assessment(
        language=request.language or rules.detect_language(request.message),
        urgency=urgency,
        stage=stage,
        reply_key=reply_key,
        session=session,
        only_emergency_reply=SETTINGS.require_review
        and not sources.is_reviewed(reply_key, _today()),
    )


# These also show Tele-MANAS, as the last contact.
_MAY_NEED_COUNSELLOR = {"overdose", rules.POSSIBLE_SELF_HARM}


def _contacts(result: Assessment) -> list[Contact]:
    contacts = _main_contacts(result)
    if _MAY_NEED_COUNSELLOR & set(result.session.danger_signs) and MENTAL_HEALTH not in contacts:
        contacts = [*contacts, MENTAL_HEALTH]
    return sources.usable(contacts)


def _main_contacts(result: Assessment) -> list[Contact]:
    if result.reply_key == "self_harm":
        return SELF_HARM
    if result.reply_key == "child_abuse":
        return CHILD_ABUSE
    if result.reply_key == result.session.support:
        return EMOTIONAL_SUPPORT
    if result.reply_key == "unknown" and not result.session.danger_signs:
        return UNKNOWN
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


_ABOUT_FEELINGS: frozenset[ReplyKey] = frozenset(
    {"self_harm", "emotional_support", "emotional_support_other", "sharing"}
)


def _emergency_steps(result: Assessment) -> list[str]:
    texts = list(REPLIES["unknown"][result.language].steps)
    if result.reply_key in _ABOUT_FEELINGS:
        texts.append(LOW_MOOD_STEP[result.language])
    return texts


def _steps(result: Assessment) -> list[Step]:
    if result.only_emergency_reply:
        return _numbered(_emergency_steps(result))
    texts = list(REPLIES[result.reply_key][result.language].steps)
    if result.reply_key == "road_accident" and result.session.who == "self":
        texts[3] = ROAD_SELF_STEP[result.language]  # "the injured person" is the user
    if result.session.stuck and result.reply_key in PRESS_STEP:
        texts[PRESS_STEP[result.reply_key]] = STUCK_STEP[result.language]
    if result.reply_key == "unknown" and not result.session.danger_signs:
        texts.append(LOW_MOOD_STEP[result.language])
    bleeding = "bleeding" in result.session.danger_signs
    if bleeding and result.reply_key not in REPLIES_WITH_BLEEDING_STEP:
        call_step = next(i for i, text in enumerate(texts) if EMERGENCY.number in text)
        step = STUCK_STEP if result.session.stuck else BLEEDING_STEP
        texts.insert(call_step + 1, step[result.language])
    return _numbered(texts)


def _numbered(texts: list[str]) -> list[Step]:
    return [Step(order=order, text=text) for order, text in enumerate(texts, start=1)]


def _call_now(result: Assessment) -> str:
    """Critical fraud and the special replies use the default sentence."""
    return CALL_NOW.get(_call_now_key(result, result.reply_key), CALL_NOW["default"])[result.language]


def _call_now_key(result: Assessment, otherwise: str) -> str:
    """Abuse at home always keeps its own sentence, because calling right now may not be safe."""
    return "domestic_violence" if result.session.incident_type == "domestic_violence" else otherwise


def _reply_text(result: Assessment) -> str:
    if result.only_emergency_reply:
        return CALL_NOW[_call_now_key(result, "default")][result.language]
    road_and_stuck = result.reply_key == "road_accident" and result.session.stuck
    # The road text says "firm pressure". The unknown text says "I am not sure what happened", which
    # is wrong when we know of a danger such as a fire or a gas leak.
    if road_and_stuck or (result.reply_key == "unknown" and result.session.danger_signs):
        return CALL_NOW["default"][result.language]
    return REPLIES[result.reply_key][result.language].text


def _questions(result: Assessment) -> list[tuple[Question, str]]:
    """The questions of this reply, in order."""
    key, language = result.reply_key, result.language
    on_phone: tuple[Question, str] = ("on_phone", ON_PHONE_QUESTION[language])
    if result.only_emergency_reply:
        return [on_phone]
    if key == "road_accident" and result.session.who == "self":
        return [("company", str(REPLIES["medical_self"][language].question))]
    if key == "unknown" and result.session.danger_signs:
        return [on_phone]
    text = REPLIES[key][language].question
    if text is None:
        return []
    found: list[tuple[Question, str]] = [(_FIRST_QUESTION[key], text)]
    if key in ("road_accident", "medical_emergency"):
        found.append(on_phone)
    if key == "minor_cut":
        found.append(("object_stuck", STUCK_QUESTION[language]))
    return found


_FIRST_QUESTION: dict[ReplyKey, Question] = {
    "road_accident": "awake",
    "medical_emergency": "awake",
    "medical_self": "company",
    "medical_unclear": "on_phone",
    "self_harm": "company",
    "violence": "safe_place",
    "domestic_violence": "safe_to_chat",
    "child_abuse": "child_safe",
    "cyber_fraud": "money_time",
    "unknown": "what_happened",
    "minor_cut": "heavy_bleeding",
    "road_damage": "anyone_hurt",
    "sharing": "feeling_safe",
}
_ASK_ONCE: frozenset[Question] = frozenset({"feeling_safe"})


def _next_question(result: Assessment) -> tuple[Question, str] | None:
    """The first question without a clear answer."""
    session = result.session
    skip = session.answered | (session.asked & _ASK_ONCE)
    return next((item for item in _questions(result) if item[0] not in skip), None)


def _with_question(session: Session, question: Question | None) -> Session:
    if question:
        return replace(session, pending=question, asked=session.asked | {question})
    # Nothing new is asked. An open safety question can still be answered later.
    open_question = session.pending if session.pending not in session.answered else None
    return replace(session, pending=open_question)


def triage(request: ChatRequest) -> TriageResponse:
    """Instant urgency. Updates a session that exists, but never creates one.

    The same message also goes to chat. If chat was faster, its next question is already open, and this
    message is no answer to that one. So answers can raise the urgency here, but are not saved.
    """
    with SESSIONS.transaction():
        before = _load(request.session_id)
        result = _assess(request, before or Session())
        if before and request.session_id:
            _save(request.session_id, replace(result.session, answered=before.answered))
    return TriageResponse(
        mode=MODE,
        language=result.language,
        urgency=result.urgency,
        danger_signs=list(result.session.danger_signs),
        emergency_card=EMERGENCY,
        call_now=_call_now(result),
        notice=NOTICE[result.language],
    )


def chat(request: ChatRequest, fallback: bool = False) -> ChatResponse:
    """fallback marks the reply as the fixed steps used when the AI fails. In the mock they are
    always the same steps."""
    with SESSIONS.transaction():
        before = _load(request.session_id)
        # An unknown or expired ID still gets help, under a new ID.
        session_id = request.session_id if before and request.session_id else uuid4().hex
        result = _assess(request, before or Session())
        question = _next_question(result)
        _save(session_id, _with_question(result.session, question[0] if question else None))
    return ChatResponse(
        session_id=session_id,
        mode=MODE,
        language=result.language,
        incident_type=result.session.incident_type,
        user_role="unknown",  # the mock does not work out who is writing
        urgency=result.urgency,
        stage=result.stage,
        reply=_reply_text(result),
        steps=_steps(result),
        contacts=_contacts(result),
        next_question=question[1] if question else None,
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


_IN_EMERGENCY = f"If this is an emergency, call {EMERGENCY.number}."


def error_for_status(status: int, trace_id: str) -> ErrorResponse:
    """A fixed message for each status, so nothing the user typed can appear in it."""
    if status >= 500:
        return _error("server_error", f"Something went wrong. {_IN_EMERGENCY}", trace_id)
    code, message = {
        400: ("bad_request", "The request could not be read."),
        404: ("not_found", "This address does not exist."),
        405: ("method_not_allowed", "This method is not allowed here."),
        413: ("too_large", f"The request is too large. {_IN_EMERGENCY}"),
        429: ("rate_limited", f"Too many requests. Please wait and try again. {_IN_EMERGENCY}"),
    }.get(status, ("request_failed", "The request could not be completed."))
    return _error(code, message, trace_id)


def invalid_request(errors: Sequence[Mapping[str, Any]], trace_id: str) -> ErrorResponse:
    """Build the error reply from field names only, never from the submitted values."""
    fields = dict.fromkeys(_field_name(error) for error in errors)
    text = "Missing or invalid: " + ", ".join(fields)
    if any(error["type"] == "string_too_long" and _field_name(error) == "message" for error in errors):
        text += f". The message is too long, the limit is {MAX_MESSAGE_LENGTH} characters. {_IN_EMERGENCY}"
    return _error("invalid_request", text, trace_id)
