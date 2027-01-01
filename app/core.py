"""Application logic. Must not import FastAPI: an MCP server will reuse this module."""

import logging
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from typing import Any, Literal, Protocol
from uuid import uuid4

from app import danger_for_guides, feelings, guide_rules, joining, privacy, questions, rules, second_incident, settings, sources, vehicles
from app.contacts import (
    ALL_CONTACTS,
    AMBULANCE,
    BY_INCIDENT,
    CHILD_ABUSE,
    EMERGENCY,
    EMERGENCY_AMBULANCE,
    EMOTIONAL_SUPPORT,
    GAS,
    MENTAL_HEALTH,
    SELF_HARM,
    UNKNOWN,
    WOMEN,
)
from app.labels import NOT_SAFE, Labels
from app.people import Who, who_needs_help
from app.questions import Answer, Question
from app.replies import (
    BLEEDING_STEP,
    CALL_NOW,
    CHAT_IS_SAFE,
    CHAT_WITH_AI,
    FOR_THE_USER,
    LOW_MOOD_STEP,
    NOBODY_ANSWERS,
    NOTICE,
    ON_PHONE_QUESTION,
    PRESS_STEP,
    REPLIES,
    REPLIES_WITH_BLEEDING_STEP,
    RIGHTS,
    RIGHTS_LABEL,
    ROAD_SELF_STEP,
    STUCK_QUESTION,
    STUCK_STEP,
    UNDER_ONE_QUESTION,
    Reply,
    ReplyKey,
    RightsKey,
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
from app.sessions import AiNotes, Session
from app.store import open_store
from app.text import clean, expand

MODE = "mock"
SCHEMA_VERSION = "1.1"
SUPPORTED_STATES = {"haryana": "Haryana"}
SETTINGS = settings.CURRENT
SESSIONS = open_store(SETTINGS.session_db, SETTINGS.max_sessions)
logger = logging.getLogger("verisahay")


class Helper(Protocol):
    """Reads one masked message. None means that it did not work. It must come back within its own time limit."""

    def read(self, message: str) -> Labels | None: ...


AI: Helper | None = None  # app/main.py connects it if USE_AI is on. This file does not know which AI it is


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


def health() -> dict[str, str | bool]:
    """ai_available is only yes or no. Why it is off, the model and the key are nobody's business."""
    return {"status": "ok", "mode": MODE, "schema_version": SCHEMA_VERSION, "ai_available": AI is not None}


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
    session: Session  # the labels that decide what the user sees
    keep: Session  # the labels to store. The findings of an AI are apart in them
    new_signs: tuple[str, ...] = ()  # found in this message
    by_rules: "Assessment | None" = None  # the result without an AI, if an AI has added something
    rights: tuple[RightsKey, ...] = ()
    # REQUIRE_REVIEW is on and the source check of the guide is missing or old: show the emergency reply instead.
    only_emergency_reply: bool = False
    # The user cannot reach the emergency number, or asks about this chat: a fixed text, and the steps of the talk stay.
    instead: Literal["", "nobody_answers", "chat_is_safe", "chat_with_ai"] = ""
    # Another incident is shown than the first one of this chat. This is the result for the whole chat.
    whole_chat: "Assessment | None" = None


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
        # "Attack or threat", and then "my husband beats me": the victim needs the quiet page and the helpline for women.
        at_home = request.incident_type != "cyber_fraud" and rules.detect_incident(request.message) == "domestic_violence"
        return "domestic_violence" if at_home else request.incident_type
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
        or replace(before, language=None) == Session()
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
    if answers.get("breathing_normally") == "no" or answers.get("baby_breathing") == "no":
        signs.append("not breathing")
    if answers.get("can_swallow") == "no":
        signs.append("unconscious")
    if answers.get("talking_normally") == "no":
        signs.append("head injury")
    if answers.get("after_a_hit") == "yes":
        signs.append("head injury")  # the nosebleed guide says to call in this case
    if answers.get("has_inhaler") == "no":
        signs.append("not breathing")
    if answers.get("bleeding_slows") == "no":
        signs.append("bleeding")
    if answers.get("danger_now") == "yes":
        signs.append("violence now")
    return signs


def _new_hints(message: str, before: Session, answers: dict[Question, Answer]) -> frozenset[guide_rules.Hint]:
    found = guide_rules.with_age(before.hints, message, answers.get("under_one")) | guide_rules.hints(message)
    found |= guide_rules.from_later_signs(danger_for_guides.signs_after(before.hints, clean(message)))
    if guide_rules.poison_by_accident(before.danger_signs, message):
        found |= {"poisoning"}  # "she drank phenyl", and later "by mistake"
    if answers.get("chemical_in_eyes") == "yes":
        found |= {"chemical_eye"}
    if answers.get("after_a_hit") == "yes":
        found |= {"head_injury"}
    if answers.get("baby_breathing") == "no":
        found |= {"not_awake"}  # first check breathing
    if rules.says_i_am_a_child(message):
        found |= {"user_is_child"}
    if rules.child_is_missing(message):
        found |= {"child_is_missing"}
    if rules.only_sees_violence(message):
        found |= {"witness"}
    elif rules.detect_incident(message) == "domestic_violence":
        found |= {"victim"}
    return found


def _guide(session: Session) -> ReplyKey | None:
    return guide_rules.choose(session.hints, session.danger_signs, session.who)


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
        # Somebody else who is not awake: check breathing first. MENTAL_HEALTH stays in the contacts.
        if session.who != "self" and "not_awake" in session.hints:
            return _MEDICAL_REPLY[session.who]
        return "self_harm"
    if rules.wants_to_harm(message):
        return "refusal_harm"
    if rules.wants_to_evade(message):
        return "refusal"
    if (guide := _guide(session)) in guide_rules.CHEMICALS:
        return guide  # also after an acid attack: rinsing cannot wait. _guide_steps keeps the violence steps
    if rules.CHILD_ABUSE in session.danger_signs:
        return "child_abuse"
    if session.small_cut and not guide:
        return "minor_cut"
    if session.incident_type == "cyber_fraud" and session.danger_signs:
        # The fraud reply starts with the fraud helpline, but bodily danger needs EMERGENCY first.
        key = rules.incident_from_signs(list(session.danger_signs))
    else:
        key = session.incident_type
    if session.damage:
        return "road_damage"
    if key in ("medical_emergency", "unknown") and guide:
        return guide
    if key == "unknown" and "child_is_missing" in session.hints and set(session.danger_signs) <= {rules.CALL_FOR_HELP}:
        return "missing_child"
    if key == "domestic_violence" and "witness" in session.hints and "victim" not in session.hints:
        return "domestic_violence_witness"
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


# A gas leak or a fallen wire may have hurt nobody. Diabetes alone is no emergency.
_NOT_ONLY_MEDICAL: frozenset[guide_rules.Hint] = guide_rules.NOT_A_GUIDE | {"gas_leak", "electric_shock"}
_NEW_FRAUD_RULE = date(2027, 1, 1)


def _rights(message: str, key: ReplyKey, session: Session) -> tuple[RightsKey, ...]:
    """General information for the end of the steps."""
    if key in ("refusal", "refusal_harm"):
        return ()
    return tuple(dict.fromkeys([*_rights_of_reply(message, key, session), *rules.rights_that_fit(message)]))


def _rights_of_reply(message: str, key: ReplyKey, session: Session) -> tuple[RightsKey, ...]:
    if key in guide_rules.CHEMICALS and rules.CHILD_ABUSE in session.danger_signs:
        return ("child_abuse", "zero_fir")
    if key in guide_rules.CHEMICALS or key == "domestic_violence_witness":
        key = session.incident_type  # an acid attack, or an accident
    if key == "road_accident":
        return () if session.who == "self" else ("good_samaritan", "hospital_payment")
    if key == "domestic_violence":
        return ("dv_rights", "zero_fir")
    if key == "violence":
        return ("zero_fir", "fir_refused")
    if key == "child_abuse":
        return ("child_abuse",)
    if key == "cyber_fraud":
        # Only if the message says when it was, and even the earliest possible day is in 2027.
        days = rules.most_days_ago(message)
        is_new = days is not None and _today() - timedelta(days=days) >= _NEW_FRAUD_RULE
        return ("fraud_now", "fraud_2027") if is_new else ("fraud_now",)
    return ()


def _all_signs(
    message: str, before: Session, new_signs: list[str], answers: dict[Question, Answer]
) -> dict[str, None]:
    """Every danger of the session, in the order it was found. A sign is never taken away."""
    signs = dict.fromkeys([*before.danger_signs, *new_signs, *_signs_from_answers(answers)])
    text = clean(message)
    if before.pending == "burn_size" and questions.says_large_burn(text):
        signs["serious burn"] = None
    if before.incident_type in ("violence", "domestic_violence") and rules.says_i_am_a_child(message):
        signs[rules.CHILD_ABUSE] = None  # "my dad hits me", and the age only in a later message
    if "user_is_child" in before.hints and rules.hurts_the_child_who_writes(message):
        signs[rules.CHILD_ABUSE] = None  # "I am 14", and later "my dad hits me"
    after_a_shock = before.support or before.incident_type in ("cyber_fraud", "violence", "domestic_violence")
    if after_a_shock and danger_for_guides.pills_after_a_shock(expand(text)):
        signs["self-harm"] = None  # "I lost all my money", and later "I took pills"
    hurt = before.small_cut or before.incident_type == "medical_emergency" or before.danger_signs
    if hurt and danger_for_guides.I_DID_IT.search(expand(text)):
        signs["self-harm"] = None  # "I cut my finger", and later "I did it on purpose"
    if before.support and danger_for_guides.MEANS_AFTER_SADNESS.search(expand(text)):
        signs["self-harm"] = None  # "I feel sad", and later "I bought pills"
    kind = "unknown" if before.damage or before.small_cut else before.incident_type  # nobody is badly hurt
    if kind == "unknown" and before.asked and not before.damage and not before.small_cut:
        kind = rules.detect_incident(message)  # "he drank alcohol", and later "he is cold and vomits"
    return signs | dict.fromkeys(danger_for_guides.signs_after(before.hints, text, kind))


def _assess(request: ChatRequest, before: Session) -> Assessment:
    """Read one message together with what the session already knows. The heart of the app. It never asks an AI."""
    session, new_signs = _read_on(request, before)
    later = _read_on(request, before.now)[0] if before.now else None
    newest = _incident_to_show(request, before, session, later)
    parts = [part for part in (later, newest) if part]
    found = [sign for sign in dict.fromkeys(sign for part in parts for sign in part.danger_signs) if sign not in session.danger_signs]
    # Whatever is shown, no danger and no answer of the later incident may get lost. What an AI found stays apart.
    signs = (*session.danger_signs, *found)
    by_ai = dict.fromkeys([*session.ai.signs, *(sign for part in parts for sign in part.ai.signs)])
    answered = session.answered.union(*(part.answered for part in parts))
    notes = replace(
        session.ai,
        signs=tuple(sign for sign in by_ai if sign not in signs),
        answered=session.ai.answered.union(*(part.ai.answered for part in parts)),
    )
    if newest:
        asked, asked_by_ai = session.asked | newest.asked, notes.asked | newest.ai.asked
        newest = replace(newest, answered=answered, asked=asked, ai=replace(newest.ai, answered=notes.answered, asked=asked_by_ai))
    session = replace(session, now=newest, danger_signs=signs, answered=answered, ai=notes)
    return _judge(request, session, [*new_signs, *found])


def _read_on(request: ChatRequest, before: Session) -> tuple[Session, list[str]]:
    """The labels of one incident after this message, and the danger signs of the message itself."""
    # The rules never see the findings of an AI. So their labels stay exactly as they would be without one.
    session, new_signs = _read_message(request, replace(before, ai=AiNotes()))
    session = replace(session, ai=before.ai)
    joined = joining.joined(before)
    if joined is not before:
        with_ai, _ = _read_message(request, replace(joined, ai=AiNotes()))
        session = joining.follow_up(session, before, with_ai)
    return session, new_signs


def _incident_to_show(request: ChatRequest, before: Session, session: Session, later: Session | None) -> Session | None:
    """The incident that decides the steps, or None for the whole chat. Only the rules decide this, never an AI."""
    if request.incident_type not in (None, "unknown"):
        return None  # the user pressed a button
    message = request.message
    alone, _ = _read_message(request, Session(language=before.language, hints=before.hints & {"user_is_child"}))
    alone_key = _reply_key(message, alone)
    choice = second_incident.choose(alone_key, _reply_key("", before.now or before), before)
    if choice == "first" or (choice == "new" and alone_key == _reply_key(message, session)):
        return None  # the labels of the whole chat already give this answer
    if choice == "new":
        return alone
    if later and set(session.danger_signs) - set(before.danger_signs) - set(later.danger_signs):
        return None  # a new danger that only fits the first incident, such as the age of a child who was hit
    return later


def _judge(request: ChatRequest, session: Session, new_signs: Iterable[str]) -> Assessment:
    """The result for the labels of a session. A second incident decides the steps, but the higher urgency counts."""
    new_signs = tuple(new_signs)
    whole = _judge_one(request, session, new_signs)
    if session.now is None:
        return whole
    newest = _judge_one(request, replace(session.now, ai=replace(session.now.ai, sent=session.ai.sent)), new_signs)
    if whole.urgency == "critical" and newest.reply_key == "cyber_fraud":
        return whole  # a danger that an AI found earlier. Money never comes before a life
    shown = replace(newest.session, discreet=newest.session.discreet or whole.session.discreet)
    result = replace(newest, session=shown, keep=session, whole_chat=whole)
    if _LEVEL[whole.urgency] > _LEVEL[newest.urgency]:
        result = replace(result, urgency=whole.urgency, stage=whole.stage)
    return result


def _judge_one(request: ChatRequest, session: Session, new_signs: tuple[str, ...]) -> Assessment:
    """With findings of an AI, the urgency is the higher of both results."""
    own = _result(request, session, new_signs)
    joined = joining.joined(session)
    if joined is session:
        return own
    result = replace(_result(request, joined, new_signs), keep=session, by_rules=own)
    if _LEVEL[own.urgency] > _LEVEL[result.urgency]:
        result = replace(result, urgency=own.urgency, stage=own.stage)
    return result


_LEVEL: dict[Urgency, int] = {"normal": 0, "urgent": 1, "critical": 2}


def _language(request: ChatRequest, before: Session) -> Language | None:
    """The button wins, then a message that shows its language, then the language of the chat."""
    found = rules.detect_language(request.message)
    is_clear = rules.language_is_clear(request.message, found, before.language)
    return request.language or (found if is_clear else before.language)


def _read_message(request: ChatRequest, before: Session) -> tuple[Session, list[str]]:
    """The labels after this message, found by the rules, and the danger signs of the message itself."""
    small_cut = _is_small_cut(request, before)
    new_signs = [] if small_cut else rules.danger_signs(request.message, before.small_cut)
    answers = _answers(request.message, before)
    signs = _all_signs(request.message, before, new_signs, answers)
    hints = guide_rules.chokes_on_an_object(_new_hints(request.message, before, answers), signs)
    damage = _only_damage(request, before, signs, answers)
    incident_type = _incident_type(request, before.incident_type, small_cut, damage)
    if incident_type == "unknown" and hints - _NOT_ONLY_MEDICAL or _is_spilled_acid(request, before, incident_type, hints):
        incident_type = "medical_emergency"
    answered = before.answered | set(answers)
    if _NOT_AWAKE & set(new_signs):
        answered |= {"awake"}  # the user has just told us
    if "bleeding" in new_signs:
        answered |= {"heavy_bleeding"}
    session = Session(
        language=_language(request, before),
        incident_type=incident_type,
        danger_signs=tuple(signs),
        discreet=before.discreet
        or incident_type == "domestic_violence"
        or rules.CHILD_ABUSE in signs,
        small_cut=small_cut,
        stuck=before.stuck
        or answers.get("object_stuck") == "yes"
        or rules.something_stuck(request.message, before.small_cut, "bleeding" in before.danger_signs),
        who=_who(request.message, new_signs, before),
        damage=damage,
        support=_support(request.message, before),
        hints=hints,
        pending=before.pending,
        asked=before.asked,
        answered=answered,
    )
    return session, new_signs


def _result(request: ChatRequest, session: Session, new_signs: tuple[str, ...]) -> Assessment:
    urgency, stage = _urgency_and_stage(request.message, session.incident_type, critical=bool(session.danger_signs))
    # A guide may still matter later: a bite can cause rabies weeks after it happened.
    may_matter = session.small_cut or session.hints - guide_rules.NOT_A_GUIDE or rules.says_strange(request.message)
    if urgency == "normal" and may_matter:
        urgency = "urgent"  # even when it is old
    reply_key = _reply_key(request.message, session)
    return Assessment(
        language=request.language or session.language or rules.detect_language(request.message),
        urgency=urgency,
        stage=stage,
        reply_key=reply_key,
        session=session,
        keep=session,
        new_signs=new_signs,
        rights=_rights(request.message, reply_key, session),
        only_emergency_reply=SETTINGS.require_review and not sources.may_show(reply_key, _today()),
        instead=_instead(request, session, new_signs),
    )


def _is_spilled_acid(request: ChatRequest, before: Session, found: IncidentType, hints: frozenset[guide_rules.Hint]) -> bool:
    """The word "acid" counts as an attack. "Acid fell on my hand" is none, and it stays critical."""
    is_new = before.incident_type in ("unknown", "medical_emergency") and request.incident_type != "violence"
    return found == "violence" and is_new and bool(hints & guide_rules.CHEMICALS) and guide_rules.spilled_by_accident(request.message)


def _instead(
    request: ChatRequest, session: Session, new_signs: tuple[str, ...]
) -> Literal["", "nobody_answers", "chat_is_safe", "chat_with_ai"]:
    message = request.message
    if rules.nobody_answers_112(message):
        return "nobody_answers"
    if not new_signs and rules.asks_about_this_chat(message) and rules.detect_incident(message) == "unknown":
        may_be_sent = AI is not None and (request.allow_ai or session.ai.sent)
        return "chat_with_ai" if may_be_sent else "chat_is_safe"
    return ""


# These also show Tele-MANAS, as the last contact.
_MAY_NEED_COUNSELLOR = {"overdose", "self-harm", rules.POSSIBLE_SELF_HARM}


def _contacts(result: Assessment) -> list[Contact]:
    contacts = _main_contacts(result)
    whole = result.whole_chat or result
    if whole.session.incident_type == "domestic_violence" and WOMEN not in contacts and result.whole_chat:
        contacts = [*contacts, WOMEN]
    if _MAY_NEED_COUNSELLOR & set(whole.session.danger_signs) and MENTAL_HEALTH not in contacts:
        contacts = [*contacts, MENTAL_HEALTH]
    if _sad_too(result) and MENTAL_HEALTH not in contacts:
        contacts = [*contacts, MENTAL_HEALTH]
    if result.instead == "nobody_answers":  # the text names both
        contacts = [*contacts, *(contact for contact in (EMERGENCY_AMBULANCE, AMBULANCE) if contact not in contacts)]
    return sources.usable(contacts)


def _sad_too(result: Assessment) -> bool:
    """ "I lost my money", and later "I cannot face my family"."""
    return bool(result.session.support) and result.session.incident_type in ("cyber_fraud", "unknown")


def _main_contacts(result: Assessment) -> list[Contact]:
    if result.reply_key == "self_harm":
        return [*SELF_HARM, WOMEN] if result.session.incident_type == "domestic_violence" else SELF_HARM
    if result.reply_key in ("child_abuse", "missing_child"):
        return CHILD_ABUSE
    if result.reply_key == result.session.support:
        return EMOTIONAL_SUPPORT
    if result.reply_key == "unknown" and not result.session.danger_signs:
        return UNKNOWN
    incident_type = result.session.incident_type
    refused = result.reply_key in ("refusal", "refusal_harm")
    if result.reply_key == "gas_leak":
        return GAS
    if refused and incident_type != "domestic_violence":
        # A victim keeps their helplines. Only the reply text is a refusal.
        if rules.CHILD_ABUSE in result.session.danger_signs:
            return CHILD_ABUSE
        if incident_type != "violence":
            return [EMERGENCY]
    contacts = BY_INCIDENT[incident_type]
    if incident_type == "unknown" and result.session.danger_signs == (rules.CALL_FOR_HELP,):
        contacts = UNKNOWN  # "help" alone may also be about feelings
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


def _needs_breathing_steps(result: Assessment) -> bool:
    """Somebody else does not breathe or is not awake, and the guide itself says nothing about it."""
    about_others = result.session.who != "self" and bool(_NOT_AWAKE & set(result.session.danger_signs))
    return about_others and result.reply_key in ("road_accident", "violence", "domestic_violence")


def _steps(result: Assessment) -> list[Step]:
    if result.only_emergency_reply:
        return _numbered(_emergency_steps(result))
    texts = _guide_steps(result) or list(REPLIES[result.reply_key][result.language].steps)
    if result.reply_key == "road_accident" and result.session.who == "self":
        texts[3] = ROAD_SELF_STEP[result.language]  # "the injured person" is the user
    if result.session.stuck and result.reply_key in PRESS_STEP:
        texts[PRESS_STEP[result.reply_key]] = STUCK_STEP[result.language]
    if result.reply_key == "unknown" and not result.session.danger_signs:
        texts.append(LOW_MOOD_STEP[result.language])
    if result.reply_key == "cyber_fraud" and result.session.support:
        texts.append(LOW_MOOD_STEP[result.language])
    bleeding = "bleeding" in result.session.danger_signs and "bleeds_inside" not in result.session.hints
    if bleeding and result.reply_key not in REPLIES_WITH_BLEEDING_STEP:
        call_step = next(i for i, text in enumerate(texts) if EMERGENCY.number in text)
        step = STUCK_STEP if result.session.stuck else BLEEDING_STEP
        texts.insert(2 if _needs_breathing_steps(result) else call_step + 1, step[result.language])
    if _needs_breathing_steps(result):
        # The first two steps are the call and the own safety. Breathing comes before bleeding.
        texts[2:2] = REPLIES["medical_emergency"][result.language].steps[1:3]
    label = RIGHTS_LABEL[result.language]
    return _numbered([*texts, *(label + RIGHTS[line][result.language] for line in result.rights)])


def _guide_reply(result: Assessment) -> Reply:
    """The fixed reply. A guide says "you" when the user is the patient."""
    by_language = REPLIES[result.reply_key]
    if result.session.who == "self":
        by_language = FOR_THE_USER.get(result.reply_key, by_language)
    return by_language[result.language]


_STEP_2 = re.compile(r"(step|कदम) 2")


def _guide_steps(result: Assessment) -> list[str]:
    """The steps of a first aid guide. In a critical case the first step names the emergency number."""
    key, language = result.reply_key, result.language
    if key not in guide_rules.HINTS:
        return []
    texts = list(_guide_reply(result).steps)
    if key == "chemical_burn" and "chemical_eye" in result.session.hints:
        texts.insert(1, REPLIES["chemical_eye"][language].steps[0])
    if result.urgency != "critical" or key == "gas_leak":
        return texts  # a call from inside a room full of gas is dangerous, so the guide says "from outside"
    if EMERGENCY.number not in texts[0]:
        texts.insert(0, REPLIES["medical_emergency"][language].steps[0])
    if result.session.who == "self" and key != "ill_baby":
        after = 2 if key == "severe_allergy" else 1  # its first two steps belong together: injector and call
        texts.insert(after, REPLIES["medical_self"][language].steps[1])  # ask someone to stay with you
    if key == "asthma_attack" and (added := len(texts) - len(_guide_reply(result).steps)):
        # "Repeat step 2" means the inhaler, also when other steps come first.
        texts[added + 3] = _STEP_2.sub(lambda found: f"{found[1]} {2 + added}", texts[added + 3])
    if key in guide_rules.CHEMICALS and result.session.incident_type in ("violence", "domestic_violence"):
        safe_place, *_, leave_the_scene = REPLIES["violence"][language].steps
        return [safe_place, *texts, leave_the_scene]
    return texts


def _numbered(texts: list[str]) -> list[Step]:
    return [Step(order=order, text=text) for order, text in enumerate(texts, start=1)]


# Guides that are not always critical, and their step that says when to call the emergency number.
_WHEN_TO_CALL: dict[ReplyKey, int] = {
    "burn": 4, "head_injury": 0, "animal_bite": 3, "chemical_eye": 1, "nosebleed": 3, "asthma_attack": 2, "ill_baby": 0,
}


def _call_now(result: Assessment) -> str:
    """Critical fraud and the special replies use the default sentence."""
    if result.reply_key == "gas_leak" and not result.only_emergency_reply:
        return REPLIES["gas_leak"][result.language].steps[3]  # call from outside
    if result.urgency != "critical" and result.reply_key in _WHEN_TO_CALL:
        return _guide_reply(result).steps[_WHEN_TO_CALL[result.reply_key]]
    return CALL_NOW.get(_call_now_key(result, result.reply_key), CALL_NOW["default"])[result.language]


def _call_now_key(result: Assessment, otherwise: str) -> str:
    """Abuse at home always keeps its own sentence, because calling right now may not be safe."""
    whole = result.whole_chat or result
    return "domestic_violence" if "domestic_violence" in (result.session.incident_type, whole.session.incident_type) else otherwise


def _reply_text(result: Assessment) -> str:
    if result.only_emergency_reply:
        return CALL_NOW[_call_now_key(result, "default")][result.language]
    if result.instead:
        texts = {"nobody_answers": NOBODY_ANSWERS, "chat_is_safe": CHAT_IS_SAFE, "chat_with_ai": CHAT_WITH_AI}
        return texts[result.instead][result.language]
    call_first = result.whole_chat and not result.session.danger_signs  # critical because of the first incident
    if (result.reply_key == "asthma_attack" or call_first) and result.urgency == "critical":
        return f"{CALL_NOW['default'][result.language]} {_guide_reply(result).text}"
    if result.reply_key == "road_accident" and _needs_breathing_steps(result):
        return REPLIES["medical_emergency"][result.language].text  # not "then stop the bleeding"
    road_and_stuck = result.reply_key == "road_accident" and result.session.stuck
    # The road text says "firm pressure". The unknown text says "I am not sure what happened", which
    # is wrong when we know of a danger such as a fire or a gas leak.
    if road_and_stuck or (result.reply_key == "unknown" and result.session.danger_signs):
        return CALL_NOW["default"][result.language]
    return _guide_reply(result).text


def _questions(result: Assessment) -> list[tuple[Question, str]]:
    """The questions of this reply, in order."""
    key, language = result.reply_key, result.language
    on_phone: tuple[Question, str] = ("on_phone", ON_PHONE_QUESTION[language])
    if result.only_emergency_reply:
        return [on_phone]
    company: tuple[Question, str] = ("company", str(REPLIES["medical_self"][language].question))
    if key == "road_accident" and result.session.who == "self":
        return [company]
    if key in FOR_THE_USER and result.session.who == "self":
        text = _guide_reply(result).question
        own: list[tuple[Question, str]] = [(_FIRST_QUESTION[key], text)] if text else []
        return [company, *own] if result.urgency == "critical" else own
    if key == "unknown" and result.session.danger_signs:
        return [on_phone]
    text = REPLIES[key][language].question
    if text is None:
        return []
    found: list[tuple[Question, str]] = [(_FIRST_QUESTION[key], text)]
    if "choking_child" in result.session.hints and key.startswith("medical_"):
        found.insert(0, ("under_one", UNDER_ONE_QUESTION[language]))
    critical_guide = key in guide_rules.HINTS and result.urgency == "critical" and key != "gas_leak"
    if key in ("road_accident", "medical_emergency") or critical_guide:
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
    "choking": "can_cough",
    "choking_baby": "baby_breathing",
    "burn": "burn_size",
    "seizure": "how_long",
    "poisoning": "what_swallowed",
    "snakebite": "breathing_normally",
    "electric_shock": "power_off",
    "gas_leak": "everyone_out",
    "drowning": "out_of_water",
    "heart_attack": "awake",
    "stroke": "when_started",
    "severe_allergy": "airway",
    "head_injury": "talking_normally",
    "low_sugar": "can_swallow",
    "animal_bite": "heavy_bleeding",
    "chemical_burn": "chemical_in_eyes",
    "chemical_eye": "what_in_eye",
    "heatstroke": "awake",
    "nosebleed": "after_a_hit",
    "asthma_attack": "has_inhaler",
    "severed_part": "bleeding_slows",
    "ill_baby": "baby_breathing",
    "swallowed_object": "battery_or_magnet",
    "missing_child": "last_seen",
    "domestic_violence_witness": "danger_now",
}
_ASK_ONCE: frozenset[Question] = frozenset({"feeling_safe"}) | questions.OPEN


def _source_links(result: Assessment) -> list[str]:
    links = sources.of_guide("unknown" if result.only_emergency_reply else result.reply_key).links
    if _needs_breathing_steps(result) and not result.only_emergency_reply:
        links = (*links, *sources.of_breathing_steps())
    lines = () if result.only_emergency_reply else result.rights
    return list(dict.fromkeys([*links, *(link for line in lines for link in sources.of_rights(line).links)]))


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
    No AI is asked here. A danger that an AI found earlier in this chat still counts, like every danger in the session.
    """
    with SESSIONS.transaction():
        before = _load(request.session_id)
        result = _assess(request, before or Session())
        if before and request.session_id:
            notes = replace(result.keep.ai, answered=before.ai.answered)
            newest, pending = result.keep.now, result.keep.pending
            if newest:
                old = before.now or before
                newest = replace(newest, answered=old.answered, ai=replace(newest.ai, answered=old.ai.answered))
            elif before.now:  # chat reads the same message next, and it may be the answer to this question
                pending = before.now.pending or pending
                notes = replace(notes, pending=before.now.ai.pending or notes.pending)
            _save(request.session_id, replace(result.keep, answered=before.answered, ai=notes, now=newest, pending=pending))
    return TriageResponse(
        mode=MODE,
        language=result.language,
        urgency=result.urgency,
        danger_signs=list((result.whole_chat or result).session.danger_signs),
        emergency_card=EMERGENCY,
        call_now=_call_now(result),
        notice=NOTICE[result.language],
    )


def _may_ask_ai(request: ChatRequest, result: Assessment) -> bool:
    """Only with the consent of the user, never for a child, and never when the reply is already critical."""
    if AI is None or not request.allow_ai or result.urgency == "critical":
        return False
    return "user_is_child" not in result.keep.hints and not result.keep.ai.child


def _ask_ai(message: str) -> Labels | None:
    """The labels of the AI, or None. Whatever goes wrong here, the rules have already read the message."""
    try:
        return AI.read(privacy.mask(message)) if AI else None
    except Exception as error:
        logger.error("ai=failed error=%s", type(error).__name__)  # the text of the error could repeat the message
        return None


def _add_labels(request: ChatRequest, session: Session, rules_only: Assessment, labels: Labels | None) -> Assessment:
    """Join the labels of the AI. The result is never lower than what the rules said before the AI was asked."""
    before = session.ai.signs
    if labels:
        session = joining.with_labels(session, labels)
        if session.now:
            session = replace(session, now=joining.with_labels(session.now, labels))
    fresh = [sign for sign in session.ai.signs if sign not in before]
    result = _judge(request, session, [*rules_only.new_signs, *fresh])
    if labels and labels.unclear and result.urgency == "normal":
        result = replace(result, urgency="urgent")  # unclear means urgent
    if _LEVEL[rules_only.urgency] > _LEVEL[result.urgency]:
        result = replace(result, urgency=rules_only.urgency, stage=rules_only.stage)
    return replace(result, language=rules_only.language)  # another message may have changed the chat in the meantime


# "No" to one of these is no danger. Every other question of the rules is a check for danger.
_HARMLESS_QUESTIONS: frozenset[Question] = frozenset({"what_happened", "on_phone", "company", "money_time"})


def _question_to_ask(result: Assessment) -> tuple[str | None, Session]:
    """The question for the user, and the session that remembers it."""
    if result.whole_chat and (newest := result.keep.now):
        text, newest = _question_to_ask(replace(result, keep=newest, whole_chat=None))
        # The question of the first incident is gone from the screen. "No" is then no answer to it.
        kept = replace(result.keep, now=newest)
        return text, replace(kept, pending=None, ai=replace(kept.ai, pending=None)) if text else kept
    shown = _next_question(result)
    if result.by_rules is None:
        return shown and shown[1], _with_question(result.keep, shown[0] if shown else None)
    own = _next_question(result.by_rules)
    checks = own is not None and own[0] not in _HARMLESS_QUESTIONS
    if own and checks and own[0] not in result.session.answered and result.urgency != "critical":
        shown = own  # the AI must not take away a question that can find a danger
    if shown and own and shown[0] == own[0]:
        kept = _with_question(result.keep, own[0])
        return shown[1], replace(kept, ai=replace(kept.ai, pending=None))
    kept = _with_question(result.keep, None if checks else own and own[0])
    if checks:
        kept = replace(kept, pending=None)  # the user never saw it, so "no" is not an answer to it
    asked = kept.ai.asked | ({shown[0]} if shown else set())
    return shown and shown[1], replace(kept, ai=replace(kept.ai, pending=shown and shown[0], asked=asked))


def chat(request: ChatRequest, fallback: bool = False) -> ChatResponse:
    """The rules read first. A critical reply goes out at once, and an AI is asked only for the other messages.

    fallback marks a reply where the AI did not work, so that the rules answered alone. The test mode sets it too.
    """
    question = None
    with SESSIONS.transaction():
        before = _load(request.session_id)
        # An unknown or expired ID still gets help, under a new ID.
        session_id = request.session_id if before and request.session_id else uuid4().hex
        result = _assess(request, before or Session())
        ask = _may_ask_ai(request, result)
        kept = result.keep
        if ask:
            kept = replace(kept, ai=replace(kept.ai, sent=True))
        else:
            question, kept = _question_to_ask(result)
        _save(session_id, kept)
    # The store is free while the AI reads. Other messages, also of this chat, do not wait.
    labels = _ask_ai(request.message) if ask else None
    if ask:
        with SESSIONS.transaction():
            now = _load(session_id)  # another message may have changed it in the meantime
            result = _add_labels(request, now or kept, result, labels)
            question, kept = _question_to_ask(result)
            if now:  # if it is gone, the user has deleted the chat, and it must stay deleted
                _save(session_id, kept)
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
        next_question=question,
        sources=_source_links(result),
        discreet_mode=result.session.discreet,
        fallback_used=fallback or (ask and labels is None),
        ai_used=labels is not None,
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
        401: ("no_access", f"A valid key is missing. {_IN_EMERGENCY}"),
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
