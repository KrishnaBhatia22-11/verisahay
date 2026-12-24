"""The labels that a reader, such as an AI, may give to a message. Must not import FastAPI or an AI package.

There is no urgency here and no free text, on purpose: a reader can name a danger, but it can never say "this is
harmless", and nothing it writes is ever shown to a user.
"""

from dataclasses import dataclass
from typing import Literal

from app import rules
from app.guide_rules import HINTS, Hint
from app.replies import REPLIES
from app.schemas import IncidentType

NOT_SAFE = "not safe"  # the user said no when asked if they are safe
SIGNS: tuple[str, ...] = tuple(
    dict.fromkeys(
        [*rules.ALL_SIGNS, rules.HARM_TO_OTHERS, rules.CHILD_ABUSE, rules.POSSIBLE_SELF_HARM, rules.CALL_FOR_HELP, NOT_SAFE]
    )
)
GUIDES: tuple[Hint, ...] = tuple(hint for hint in HINTS if hint in REPLIES)
NO_GUIDE = "none"
Person = Literal["self", "someone_else", "witness", "unknown"]
YesNo = Literal["yes", "no", "unknown"]


@dataclass(frozen=True)
class Labels:
    danger_signs: tuple[str, ...] = ()
    incident_type: IncidentType = "unknown"
    who: Person = "unknown"
    is_child: YesNo = "unknown"  # is the person who writes under 18?
    guide: str = NO_GUIDE
    unclear: bool = False
