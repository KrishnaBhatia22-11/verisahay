"""Check the answer of an AI. Only a complete answer with known labels passes. Everything else is thrown away."""

import json
from typing import Any, get_args

from app.ai.reader import ReadError
from app.labels import GUIDES, NO_GUIDE, SIGNS, Labels, Person, YesNo
from app.schemas import IncidentType

LONGEST = 4_000  # characters. A real answer has about 200
MOST_SIGNS = 10

_ALLOWED: dict[str, tuple[str, ...]] = {
    "incident_type": get_args(IncidentType),
    "who": get_args(Person),
    "is_child": get_args(YesNo),
    "guide": (*GUIDES, NO_GUIDE),
}

# The same rules, for the provider. It makes a wrong answer rare, but parse() never relies on it.
SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "danger_signs": {"type": "array", "items": {"type": "string", "enum": list(SIGNS)}, "maxItems": MOST_SIGNS},
        **{name: {"type": "string", "enum": list(values)} for name, values in _ALLOWED.items()},
        "unclear": {"type": "boolean"},
    },
    "required": ["danger_signs", *_ALLOWED, "unclear"],
    "additionalProperties": False,
}


def _no_field_twice(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    if len(dict(pairs)) != len(pairs):
        raise ValueError
    return dict(pairs)


def parse(text: object) -> Labels:
    """The labels, or ReadError. "unknown_label": the shape is right, but we do not know a label. Everything else that is
    wrong is a "bad_answer". The error never contains the answer or the label."""
    found = _with_right_shape(text)
    if found is None:
        raise ReadError("bad_answer")
    if not (set(found["danger_signs"]) <= set(SIGNS) and all(found[name] in allowed for name, allowed in _ALLOWED.items())):
        raise ReadError("unknown_label")
    return Labels(**{**found, "danger_signs": tuple(dict.fromkeys(found["danger_signs"]))})


def _with_right_shape(text: object) -> dict[str, Any] | None:
    """Exactly our fields, and each with its type. The labels themselves are not checked here."""
    if not isinstance(text, str) or len(text) > LONGEST:
        return None
    try:
        found = json.loads(text, object_pairs_hook=_no_field_twice)
    except (ValueError, RecursionError):
        return None
    if not isinstance(found, dict) or set(found) != set(SCHEMA["required"]):
        return None
    signs = found["danger_signs"]
    if not isinstance(signs, list) or len(signs) > MOST_SIGNS or not all(isinstance(sign, str) for sign in signs):
        return None
    if not all(isinstance(found[name], str) for name in _ALLOWED) or not isinstance(found["unclear"], bool):
        return None
    return found
