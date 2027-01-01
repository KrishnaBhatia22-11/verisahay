"""Where every contact, guide and step comes from, and whether the check is too old.

Must not import FastAPI. Krishna decided that no doctor or lawyer reviews the guides. A guide may be shown when every
step has a source link or is marked as our own caution, and the check is not too old. This is weaker than a review by
an expert, so every guide carries the label in app/replies.py.
An old helpline stays visible, because hiding it is more dangerous than showing it.
scripts/check_sources.py lists what is old or incomplete.
"""

from dataclasses import dataclass
from datetime import date
from typing import Literal

from app.contacts import ALL_CONTACTS, CHILD, EMERGENCY, MENTAL_HEALTH, WOMEN
from app.replies import REPLIES, RIGHTS, ReplyKey, RightsKey
from app.schemas import Contact

Kind = Literal["contact", "law", "guide"]
MAX_AGE_DAYS: dict[Kind, int] = {"contact": 30, "law": 90, "guide": 180}
CHECKED_BY = "AI source check"
LAST_CHECKED = date(2026, 12, 23)
OWN_CAUTION = "own caution"  # no source was found: a careful step of our own

# From docs/GUIDE_SOURCES.md, section 9. A test compares them.
LINKS: dict[str, str] = {
    "S1": "https://www.resus.org.uk/library/2025-resuscitation-guidelines/first-aid-guidelines",
    "S2": "https://www.sja.org.uk/first-aid-advice/choking/",
    "S3": "https://www.sja.org.uk/first-aid-advice/baby-choking/",
    "S4": "https://www.nhs.uk/conditions/burns-and-scalds/treatment/",
    "S5": "https://npcbvi.mohfw.gov.in/Douments/Training_Manuals/Expanded_services_HWC_non_Eye/Emergency_Care/Emergency_Care_Module_for_ASHA.pdf",
    "S6": "https://www.sja.org.uk/first-aid-advice/seizure/",
    "S7": "https://cpr.heart.org/en/resuscitation-science/2024-first-aid-guidelines",
    "S8": "https://www.sja.org.uk/first-aid-advice/poisoning/",
    "S9": "https://www.who.int/teams/control-of-neglected-tropical-diseases/snakebite-envenoming/treatment",
    "S10": "https://ncdc.mohfw.gov.in/wp-content/uploads/2024/07/NATIONAL-ACTION-PLAN-FOR-PREVENTION-AND-CONTROL-OF-SNAKEBITE-ENVENOMING-NAPSE.pdf",
    "S11": "https://www.sja.org.uk/first-aid-advice/electrocution/",
    "S12": "https://electricalsafety.qld.gov.au/what-do-electrical-emergency",
    "S13": "https://pmuy.gov.in/docs/Consumer_Guidance.pdf",
    "S14": "https://pib.gov.in/PressReleasePage.aspx?PRID=2197009",
    "S15": "https://emsd.gov.hk/en/gas_safety/gas_safety_tips_to_users/handling_of_gas_leakage/index.html",
    "S16": "https://portal.ct.gov/PURA/Gas-Pipeline-Safety/What-To-Do-If--You-Smell-Propane-Gas",
    "S17": "https://cdc.gov/natural-disasters/response/what-to-do-protect-yourself-from-electrical-hazards.html",
    "S18": "https://www.sja.org.uk/first-aid-advice/drowning/",
    "S19": "https://www.sja.org.uk/first-aid-advice/heart-attack/",
    "S20": "https://www.sja.org.uk/first-aid-advice/stroke/",
    "S21": "https://www.sja.org.uk/first-aid-advice/anaphylaxis/",
    "S22": "https://www.sja.org.uk/first-aid-advice/head-injury/",
    "S23": "https://www.sja.org.uk/first-aid-advice/diabetes/",
    "S24": "https://www.sja.org.uk/first-aid-advice/severe-bleeding/",
    "S25": "https://www.nhs.uk/conditions/cuts-and-grazes/",
    "L1": "https://pib.gov.in/PressReleasePage.aspx?PRID=1660551",
    "L2": "https://pib.gov.in/PressReleasePage.aspx?PRID=2211227",
    "L3": "https://cdn.ncw.gov.in/wp-content/uploads/2022/12/TheProtectionofWomenfromDomesticViolenceAct2005_0.pdf",
    "L4": "https://cdnbbsr.s3waas.gov.in/s3ae1eaa32d10b6c886981755d579fb4d8/uploads/2024/06/202406211828954661.pdf",
    "L5": "https://www.indiacode.nic.in/bitstream/123456789/15303/1/pocso_act%2c_2012.pdf",
    "L6": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13543",
    "L7": "https://pib.gov.in/PressReleasePage.aspx?PRID=2290377",
    "L8": "https://www.womensaid.ie/get-help/your-rights-options/safety-planning/",
    "S26": "https://www.who.int/news-room/fact-sheets/detail/rabies",
    "S27": "https://ncdc.mohfw.gov.in/uploads/pdf/NCDC%20Wound%20Washing%20Infographic.pdf",
    "S28": "https://www.nhs.uk/conditions/snake-bites/",
    "S29": "https://www.who.int/news-room/fact-sheets/detail/burns",
    "S30": "https://www.nhs.uk/nhs-services/urgent-and-emergency-care-services/when-to-call-999/",
    "S31": "https://www.gov.uk/guidance/the-highway-code/annex-7-first-aid-on-the-road",
    "S32": "https://www.sja.org.uk/first-aid-advice/traffic-collision/",
    "S33": "https://www.nhs.uk/mental-health/feelings-symptoms-behaviours/feelings-and-symptoms/low-mood-sadness-depression/",
    "S34": "https://111.wales.nhs.uk/encyclopaedia/f/article/firstaid/",
    "S35": "https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=53185",
    "S36": "https://www.avonandsomerset.police.uk/victims-witnesses-and-offenders/preserving-evidence/",
    "S37": "https://eastamb.nhs.uk/your-service/using-999",
    "S38": "https://www.nhs.uk/conditions/acid-and-chemical-burns/",
    "S39": "https://www.nhs.uk/conditions/eye-injuries/",
    "S40": "https://www.nhs.uk/conditions/heat-exhaustion-and-heatstroke/",
    "S41": "https://www.nhs.uk/conditions/nosebleed/",
    "S42": "https://www.nhs.uk/conditions/asthma/asthma-attack/",
    "S43": "https://www.sja.org.uk/first-aid-advice/asthma-attack/",
    "S44": "https://medlineplus.gov/ency/article/000006.htm",
    "S45": "https://www.nhs.uk/conditions/baby/health/is-your-baby-or-toddler-seriously-ill/",
    "S46": "https://healthychildren.org/English/safety-prevention/at-home/Pages/What-Parents-Need-to-Know-about-Button-and-Lithium-Coin-Batteries.aspx",
    "S47": "https://www.chop.edu/news/health-tip/swallowed-button-battery-emergency",
    "S48": "https://www.nemours.org/kidshealth/parents/articles/safety-batteries.html",
    "S49": "https://medlineplus.gov/ency/article/000036.htm",
    "S50": "https://www.gov.uk/guidance/domestic-abuse-how-to-get-help",
    "S51": "https://www.womensaid.org.uk/information-support/the-survivors-handbook/im-worried-about-someone-else/",
    # The official page of a helpline, for steps that say to call it.
    "emergency": EMERGENCY.source,
    "S52": "https://www.nhs.uk/mental-health/feelings-symptoms-behaviours/behaviours/help-for-suicidal-thoughts/",
    "tele_manas": MENTAL_HEALTH.source,
    "women": WOMEN.source,
    "child": CHILD.source,
}

_OWN = (OWN_CAUTION,)
_CALL = ("emergency",)
_PRESS = ("S1", "S5", "S24")
_CPR = ("S1", "S18")
_NOTHING_TO_EAT = ("S8", "S20", "S34", OWN_CAUTION)
_STAY = ("S30", "S37")
_LISTEN = ("S1",)


def _all(count: int, *names: str) -> tuple[tuple[str, ...], ...]:
    """docs/GUIDE_SOURCES.md names the sources of a whole guide, not of each step."""
    return (names,) * count


# For every step, in order: names from LINKS, or OWN_CAUTION. Both together: a part of the step is our own.
STEP_SOURCES: dict[ReplyKey, tuple[tuple[str, ...], ...]] = {
    # guides from docs/GUIDE_SOURCES.md, section 2
    "choking": (("S1", "S2", OWN_CAUTION), *_all(4, "S1", "S2")),  # S2 calls later than we do
    "choking_baby": _all(5, "S3"),
    "burn": (*_all(3, "S4", "S5", "S17"), ("S4", "S5", "S17", "S29"), ("S4", "S5", "S17")),
    "seizure": _all(5, "S6", "S7"),
    "poisoning": _all(5, "S8", "S5"),
    "snakebite": (("S9", "S10", "S1", "S28"), *_all(4, "S9", "S10", "S1")),
    "electric_shock": _all(4, "S11", "S12", "S17"),
    "gas_leak": _all(5, "S13", "S14", "S15", "S16"),
    "drowning": _all(5, "S1", "S18"),
    "heart_attack": _all(5, "S1", "S19"),
    "stroke": _all(3, "S1", "S20"),
    "severe_allergy": _all(4, "S1", "S21"),
    "head_injury": _all(4, "S22", "S5"),
    "low_sugar": _all(4, "S23", "S1", "S7"),
    "animal_bite": (*_all(3, "S26", "S27", "S5"), _OWN),
    "chemical_burn": (("S38", OWN_CAUTION), *_all(2, "S38"), ("S38", OWN_CAUTION), ("S38",)),
    "chemical_eye": (("S39",), ("S39", "S38", OWN_CAUTION), *_all(3, "S39")),
    "heatstroke": (*_all(3, "S40"), ("S40", OWN_CAUTION), ("S40",)),
    "nosebleed": (*_all(3, "S41"), ("S41", OWN_CAUTION)),
    "asthma_attack": (*_all(4, "S42", "S43"), ("S43",)),
    "severed_part": (*_all(2, "S44", "S1", "S34"), ("S44", "S1"), *_all(2, "S44", "S1", "S34")),
    "ill_baby": (*_all(4, "S45"), _OWN),
    "swallowed_object": (("S48", "S49", OWN_CAUTION), ("S46", "S47", "S48", "S49", OWN_CAUTION), ("S46", "S47", "S48"), ("S46", "S48"), ("S46", "S48", OWN_CAUTION)),
    # older guides, from section 4. A step that section 4 does not name is marked as our own caution.
    "road_accident": (_CALL, ("S31", "S32"), _PRESS, ("S7", "S22")),
    "medical_emergency": (_CALL, _CPR, _CPR, _NOTHING_TO_EAT),
    "medical_self": (_CALL, (*_STAY, OWN_CAUTION), ("S30", OWN_CAUTION), _NOTHING_TO_EAT),
    "medical_unclear": (_CALL, _STAY, _CPR, _NOTHING_TO_EAT),
    "violence": (_OWN, _CALL, _PRESS, ("S36", OWN_CAUTION)),
    "domestic_violence": (_CALL, ("L8",), ("women",), ("L8", OWN_CAUTION)),
    "domestic_violence_witness": (("S50",), ("S51",), ("S51", OWN_CAUTION), ("women", "S50", OWN_CAUTION)),
    "missing_child": (("emergency", OWN_CAUTION), ("child", OWN_CAUTION)),
    "cyber_fraud": (("L6", "L7"), ("L6", "L7"), _OWN, ("S35", OWN_CAUTION)),
    "unknown": (_CALL, _OWN),
    "self_harm": (_CALL, ("tele_manas",), ("S1", OWN_CAUTION)),
    "child_abuse": (_CALL, ("child",)),
    "minor_cut": (("S24", "S25"), _PRESS, ("S25",), ("S25",)),
    "road_damage": (("S32", OWN_CAUTION), ("S31", "S32"), _CALL),
    "emotional_support": (("tele_manas",), ("S33", OWN_CAUTION), ("S33",), _CALL),
    "emotional_support_other": (_LISTEN, _LISTEN, ("tele_manas",), ("S33", OWN_CAUTION), _CALL),
    "sharing": (("tele_manas",), _CALL),
}
RIGHTS_SOURCES: dict[RightsKey, tuple[str, ...]] = {
    "good_samaritan": ("L1",),
    "hospital_payment": ("L2",),
    "dv_rights": ("L3",),
    "zero_fir": ("L4",),
    "fir_refused": ("L4",),
    "child_abuse": ("L5",),
    "fraud_now": ("L6", "L7"),
    "fraud_2027": ("L6",),
}


@dataclass(frozen=True)
class Source:
    name: str
    kind: Kind
    links: tuple[str, ...] = ()
    checked_by: str = ""  # empty: nobody has checked it
    checked: date | None = None
    incomplete: bool = False  # a step has neither a source nor the mark "own caution"

    def is_old(self, today: date) -> bool:
        """Never checked, or a date in the future, counts as old too."""
        return self.checked is None or not 0 <= (today - self.checked).days <= MAX_AGE_DAYS[self.kind]

    def is_usable(self, today: date) -> bool:
        return bool(self.checked_by.strip() and self.links) and not self.incomplete and not self.is_old(today)


# The choice "Thoughts of hurting myself" on the page. Each step is said by the page named here, opened on 1 January 2027.
HURT_MYSELF_SOURCES: tuple[tuple[str, ...], ...] = (("emergency", "S52"), ("tele_manas",), ("S52",), ("S52",))

# These only say no, so there is no step to check.
NOT_A_GUIDE: frozenset[ReplyKey] = frozenset({"refusal", "refusal_harm"})
# Numbers of helplines that were closed. EMERGENCY stays, even if it is listed here.
SWITCHED_OFF: frozenset[str] = frozenset()


def usable(contacts: list[Contact]) -> list[Contact]:
    return [contact for contact in contacts if contact == EMERGENCY or contact.number not in SWITCHED_OFF]


def _links(names: tuple[tuple[str, ...], ...]) -> tuple[str, ...]:
    return tuple(dict.fromkeys(LINKS[name] for step in names for name in step if name in LINKS))


def _is_complete(guide: ReplyKey) -> bool:
    steps = STEP_SOURCES.get(guide, ())
    known = all(step and set(step) <= {*LINKS, OWN_CAUTION} for step in steps)
    return known and all(len(steps) == len(reply.steps) for reply in REPLIES[guide].values())


def of_guide(guide: ReplyKey) -> Source:
    if guide not in STEP_SOURCES:
        return Source(guide, "guide", incomplete=True)
    links = _links(STEP_SOURCES[guide])
    return Source(guide, "guide", links, CHECKED_BY, LAST_CHECKED, incomplete=not _is_complete(guide))


def of_breathing_steps() -> tuple[str, ...]:
    """Steps 2 and 3 of the general medical guide. An accident and an attack borrow them."""
    return _links(STEP_SOURCES["medical_emergency"][1:3])


def of_rights(line: RightsKey) -> Source:
    return Source(line, "law", _links((RIGHTS_SOURCES[line],)), CHECKED_BY, LAST_CHECKED)


def may_show(guide: ReplyKey, today: date) -> bool:
    return guide in NOT_A_GUIDE or of_guide(guide).is_usable(today)


def all_sources() -> list[Source]:
    contacts = [
        Source(f"{contact.number} {contact.name}", "contact", (contact.source,), CHECKED_BY, contact.last_checked)
        for contact in ALL_CONTACTS
    ]
    return [
        *contacts,
        *(of_guide(key) for key in REPLIES if key not in NOT_A_GUIDE),
        *(of_rights(line) for line in RIGHTS),
    ]
