"""Where every contact and guide comes from, who approved it, and whether it is too old.

Must not import FastAPI. An old helpline stays visible, because hiding it is more dangerous than showing it.
scripts/check_sources.py lists what is old or not reviewed.
"""

from dataclasses import dataclass
from datetime import date
from typing import Literal

from app.contacts import ALL_CONTACTS, EMERGENCY
from app.replies import REPLIES, ReplyKey
from app.schemas import Contact

Kind = Literal["contact", "law", "guide"]
MAX_AGE_DAYS: dict[Kind, int] = {"contact": 30, "law": 90, "guide": 180}


@dataclass(frozen=True)
class Source:
    name: str
    kind: Kind
    source: str = ""
    approved_by: str = ""  # empty: nobody has reviewed it
    checked: date | None = None

    def is_old(self, today: date) -> bool:
        """Never checked, or a date in the future, counts as old too."""
        return self.checked is None or not 0 <= (today - self.checked).days <= MAX_AGE_DAYS[self.kind]

    def is_reviewed(self, today: date) -> bool:
        return bool(self.approved_by.strip() and self.source) and not self.is_old(today)


# Fill this in only after a real review, with the reviewer's name and the official source.
GUIDE_REVIEWS: dict[ReplyKey, Source] = {}
# These only say no. There is nothing in them that an expert could review.
NOT_A_GUIDE: frozenset[ReplyKey] = frozenset({"refusal", "refusal_harm"})
# Numbers of helplines that were closed. EMERGENCY stays, even if it is listed here.
SWITCHED_OFF: frozenset[str] = frozenset()


def usable(contacts: list[Contact]) -> list[Contact]:
    return [contact for contact in contacts if contact == EMERGENCY or contact.number not in SWITCHED_OFF]


def is_reviewed(guide: ReplyKey, today: date) -> bool:
    return guide in NOT_A_GUIDE or (guide in GUIDE_REVIEWS and GUIDE_REVIEWS[guide].is_reviewed(today))


def all_sources() -> list[Source]:
    contacts = [
        Source(f"{contact.number} {contact.name}", "contact", contact.source, checked=contact.last_checked)
        for contact in ALL_CONTACTS
    ]
    guides = [GUIDE_REVIEWS.get(key, Source(key, "guide")) for key in REPLIES if key not in NOT_A_GUIDE]
    return contacts + guides
