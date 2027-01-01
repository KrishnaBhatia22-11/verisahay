"""Does a message tell about another incident than the one the chat is about? Must not import FastAPI.

The labels of the whole chat stay as they are, so no danger is ever forgotten. The answer here only decides which
steps the user sees. If a message could be a detail of the first incident, the first answer stays.
"""

from typing import Literal

from app import rules
from app.replies import ReplyKey
from app.sessions import Session

Choice = Literal["new", "same", "first"]  # a new incident, the one that is shown now, or the answer for the whole chat

# Something else happened. These do not come from an accident or an illness that was told before.
_EVENTS: frozenset[ReplyKey] = frozenset(
    {"animal_bite", "snakebite", "burn", "chemical_burn", "chemical_eye", "gas_leak", "electric_shock", "drowning", "choking", "choking_baby", "poisoning", "swallowed_object"}
)
# An illness of its own.
_ILLNESSES: frozenset[ReplyKey] = frozenset({"asthma_attack", "severe_allergy", "ill_baby", "low_sugar"})
# These can come from a crash, a hit or another illness.
_SYMPTOMS: frozenset[ReplyKey] = frozenset({"head_injury", "nosebleed", "severed_part", "heart_attack", "stroke", "seizure", "heatstroke"})
_GUIDES = _EVENTS | _ILLNESSES | _SYMPTOMS
_VIOLENCE = ("violence", "domestic_violence")
_CANNOT_BREATHE = {"unconscious", "not breathing", "no heartbeat", "strangling or choking", "severe allergy", "drowning"}
# "Do not touch any switch" and "do not touch the person" protect the helper. They stay as long as they may be needed.
_PROTECT: frozenset[ReplyKey] = frozenset({"gas_leak", "electric_shock"})
_CHEMICALS: frozenset[ReplyKey] = frozenset({"chemical_burn", "chemical_eye"})
_AIRWAY: frozenset[ReplyKey] = frozenset({"choking", "choking_baby", "swallowed_object", "poisoning", "severe_allergy", "asthma_attack"})


def choose(alone: ReplyKey, shown: ReplyKey, chat: Session) -> Choice:
    """alone: the reply for this message without the chat. shown: the reply so far. chat: the labels before this message."""
    if alone == shown:
        return "same"
    signs = set(chat.danger_signs)
    if signs & {"self-harm", rules.CHILD_ABUSE}:
        return "first"
    if alone in _VIOLENCE:
        return "first"  # nothing else has a higher rank, so the whole chat is already about violence
    is_critical, after_violence = bool(signs), chat.incident_type in _VIOLENCE
    if alone == "cyber_fraud":
        # Money never comes before a life, and it can be a part of abuse.
        return "first" if after_violence else "same" if is_critical else "new"
    if alone == "road_accident":
        return "new" if after_violence and not signs & _CANNOT_BREATHE else "first"
    if alone not in _GUIDES:
        return "same"
    if signs & _CANNOT_BREATHE and alone not in _PROTECT:
        return "same"  # breathing comes first
    if after_violence and (alone in _SYMPTOMS or alone in ("burn", *_CHEMICALS)):
        return "first"  # the attacker may have done it, and going to a safe place comes first
    if chat.incident_type == "road_accident" and alone in _SYMPTOMS:
        return "first"
    if shown in _VIOLENCE or shown in ("cyber_fraud", "road_accident", "road_damage"):
        return "new"
    return "new" if _fits_after_a_guide(alone, shown) else "same"


def _fits_after_a_guide(alone: ReplyKey, shown: ReplyKey) -> bool:
    """After one medical guide only another event is clearly new. Everything else may be the same illness."""
    if shown in _PROTECT or (shown == "drowning" and alone not in _PROTECT):
        return False
    if shown in ("burn", "animal_bite") and alone not in _CHEMICALS:
        return True  # a small, clear injury. A worse symptom must not wait behind it
    if alone not in _EVENTS:
        return False
    if {alone, shown} <= _AIRWAY or {alone, shown} <= _CHEMICALS | {"burn"}:
        return False
    return not (shown == "snakebite" and alone in ("animal_bite", "poisoning"))
