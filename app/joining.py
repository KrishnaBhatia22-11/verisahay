"""Join what the rules found with what an AI found. Must not import FastAPI or an AI package.

The two are kept apart in the session. The labels of the rules are always exactly what they would be without an AI,
and the findings of the AI are in Session.ai. So the AI can add something, but it has no way to take something away.

Who decides about the guide, from the top:
1. A refusal, and the reply about this chat.
2. Any danger, from the rules or the AI. The reply is chosen from all signs together, by the same code as without an AI.
3. The guide or the incident that the rules chose.
4. The guide or the incident of the AI, only where the rules have the general medical reply or the "unknown" one.
"""

from dataclasses import replace

from app import guide_rules, rules
from app.labels import GUIDES, SIGNS, Labels
from app.people import Who
from app.sessions import AiNotes, Session

# These guides are only for a danger. So a reader that names the guide has also named the danger.
SIGN_OF_GUIDE: dict[str, str] = {
    "choking": "strangling or choking",
    "choking_baby": "strangling or choking",
    "seizure": "seizure",
    "poisoning": "poisoning",
    "snakebite": "snakebite",
    "electric_shock": "electric shock",
    "gas_leak": "gas leak",
    "drowning": "drowning",
    "heart_attack": "chest pain",
    "stroke": "stroke",
    "severe_allergy": "severe allergy",
    "low_sugar": "low blood sugar",
    "chemical_burn": "serious burn",
    "heatstroke": "shock or collapse",
    "severed_part": "amputation or crush",
    "swallowed_object": "swallowed object",
}
# A wrong guess here can harm: sugar for somebody with high sugar, or "it was an accident" after a suicide attempt.
# The danger counts, but only the rules may choose these two guides.
ONLY_BY_RULES = {"low_sugar", "poisoning"}
_NOT_AWAKE = {"unconscious", "not breathing", "no heartbeat"}
_WHO: dict[str, Who] = {"self": "self", "someone_else": "other", "witness": "other"}


def with_labels(session: Session, labels: Labels) -> Session:
    """The session with new findings of the AI. Nothing that is already there is removed."""
    notes = session.ai
    signs = [sign for sign in labels.danger_signs if sign in SIGNS]
    if labels.guide in SIGN_OF_GUIDE:
        signs.append(SIGN_OF_GUIDE[labels.guide])
    child = notes.child or labels.is_child == "yes"
    incident_type = max(notes.incident_type, labels.incident_type, key=rules.INCIDENT_RANK.__getitem__)
    attacked = {"violence", "domestic_violence"} & {session.incident_type, incident_type}
    if child and attacked and "witness" not in session.hints and labels.who != "witness":
        signs.append(rules.CHILD_ABUSE)
    hints = notes.hints
    if labels.guide in GUIDES and labels.guide not in ONLY_BY_RULES:
        hints = hints & guide_rules.NOT_A_GUIDE | {labels.guide}  # the newest guide
    added = replace(
        session,
        ai=replace(
            notes,
            signs=tuple(dict.fromkeys([*notes.signs, *signs])),
            hints=hints,
            incident_type=incident_type,
            who=_WHO.get(labels.who, notes.who),
            child=child,
        ),
    )
    # Once the user has seen the reply about violence at home, the chat stays discreet, whatever comes later.
    return replace(added, ai=replace(added.ai, discreet=joined(added).discreet))


def _incident_type(session: Session) -> rules.IncidentType:
    """It can only move up the same order that the rules use."""
    notes, own = session.ai, session.incident_type
    if notes.signs:
        found = [own, rules.incident_from_signs(list(notes.signs))]
        if own == "unknown":
            found.append(notes.incident_type)
        return max(found, key=rules.INCIDENT_RANK.__getitem__)
    if own != "unknown" or session.support or "child_is_missing" in session.hints:
        return own  # the rules have a reply for this
    return notes.incident_type


def _may_add_a_guide(session: Session) -> bool:
    if session.incident_type not in ("unknown", "medical_emergency"):
        return False
    if not session.ai.signs and (session.small_cut or session.support or "child_is_missing" in session.hints):
        return False
    return guide_rules.choose(session.hints, session.danger_signs, session.who) is None


def joined(session: Session) -> Session:
    """The labels that decide what the user sees. Without findings of an AI it is the same session."""
    notes = session.ai
    if notes == AiNotes(sent=notes.sent):
        return session
    signs = tuple(dict.fromkeys([*session.danger_signs, *notes.signs]))
    who = session.who if session.who != "unclear" else notes.who
    if session.who == "unclear" and who == "self" and _NOT_AWAKE & set(signs):
        who = "unclear"  # somebody who is not awake does not write
    added = notes.hints if _may_add_a_guide(session) else notes.hints & guide_rules.NOT_A_GUIDE
    incident_type = _incident_type(session)
    if incident_type == "unknown" and added - guide_rules.NOT_A_GUIDE - {"gas_leak", "electric_shock"}:
        incident_type = "medical_emergency"
    return replace(
        session,
        incident_type=incident_type,
        danger_signs=signs,
        discreet=session.discreet or notes.discreet or incident_type == "domestic_violence" or rules.CHILD_ABUSE in signs,
        small_cut=session.small_cut and not notes.signs,
        damage=session.damage and not notes.signs,
        who=who,
        hints=session.hints | added,
        pending=notes.pending or session.pending,
        asked=session.asked | notes.asked,
        answered=session.answered | notes.answered,
        ai=AiNotes(sent=notes.sent),
    )


def follow_up(session: Session, before: Session, read_with_ai: Session) -> Session:
    """Keep what a later message means together with the earlier findings of the AI.

    read_with_ai is the same message, read by the rules after joined(before). "It bit me" after a snake that only the AI
    noticed is an example.
    """
    notes = before.ai
    return replace(
        session,
        ai=replace(
            notes,
            signs=tuple(dict.fromkeys([*notes.signs, *(s for s in read_with_ai.danger_signs if s not in session.danger_signs)])),
            hints=notes.hints | (read_with_ai.hints - session.hints),
            answered=notes.answered | (read_with_ai.answered - session.answered),
        ),
    )
