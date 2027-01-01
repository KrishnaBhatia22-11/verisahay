"""Write the parts of the page that come from the app:
    web/steps.js    which picture and which source belong to a step
    web/guides.js   fixed guides and helplines, so that they open without internet
    web/sw.js       only its two lines with the version and the list of files

Run from the project folder, after a change in app/replies.py, app/sources.py, app/contacts.py or web/: python -m scripts.build_page_data
The API sends the text of a step and nothing about it. So the page looks a step up by a short code made from its text.
A test fails if a file is out of date.
"""

import hashlib
import json
import re
from pathlib import Path
from typing import get_args
from urllib.parse import urlsplit

from app import core, questions, sources
from app.contacts import ALL_CONTACTS, SELF_HARM
from app.replies import BLEEDING_STEP, FOR_THE_USER, HURT_MYSELF, LOW_MOOD_STEP, ON_PHONE_QUESTION, REPLIES, ROAD_SELF_STEP, ReplyKey, STUCK_QUESTION, STUCK_STEP, UNDER_ONE_QUESTION
from app.schemas import IncidentType, Language, Urgency

LANGUAGES: tuple[Language, ...] = get_args(Language)
WEB = Path(__file__).parent.parent / "web"
FILE = WEB / "steps.js"
GUIDES_FILE = WEB / "guides.js"
WORKER = WEB / "sw.js"

# Guide -> number of the step, from 0 -> picture in web/art/. A picture shows nothing that the step does not say.
# Violence at home, self-harm and a hurt child have no pictures on purpose.
PICTURES: dict[str, dict[int, str]] = {
    "road_accident": {0: "call", 1: "safe", 2: "press", 3: "nomove"},
    "medical_emergency": {0: "call", 1: "check", 2: "speaker", 3: "nofood"},
    "medical_self": {0: "call", 3: "nofood"},
    "medical_unclear": {0: "call", 3: "nofood"},
    "violence": {0: "shop", 1: "call", 2: "press", 3: "evidence"},
    "cyber_fraud": {0: "call1930", 1: "bank", 2: "shots", 3: "nootp"},
    "heart_attack": {0: "call", 1: "sit", 2: "stay", 3: "medask", 4: "speaker"},
    "choking": {0: "phone", 1: "cough", 2: "blows", 3: "thrust"},
    "choking_baby": {0: "phone"},
    "burn": {1: "tap", 2: "bangle", 3: "noice"},
    "minor_cut": {1: "press"},
    "severed_part": {0: "call", 1: "press"},
}
# The same for the texts where the user is the patient. Pictures with a helper do not fit there.
PICTURES_FOR_THE_USER: dict[str, dict[int, str]] = {"burn": {1: "tap", 2: "bangle", 3: "noice"}, "heart_attack": {0: "call"}}

# Guide -> number of the step -> name of a reason in web/texts.js. Only reasons that the named source itself gives.
# Every one of these pages was opened on 1 January 2027. All other steps say that there is no reason here.
REASONS: dict[str, dict[int, tuple[str, str]]] = {
    "road_accident": {1: ("why_traffic", "S32"), 2: ("why_press", "S24"), 3: ("why_neck", "S22")},
    "violence": {2: ("why_press", "S24")},
    "minor_cut": {1: ("why_press", "S24")},
    "severed_part": {1: ("why_press", "S24")},
    "heart_attack": {2: ("why_watch", "S19")},
    "choking": {1: ("why_cough", "S2"), 2: ("why_blows", "S2"), 3: ("why_thrusts", "S2")},
    "seizure": {0: ("why_seizure", "S6")},
    "head_injury": {1: ("why_neck", "S22")},
    "domestic_violence": {1: ("why_kitchen", "L8")},
}

PUBLISHERS = {
    "112.gov.in": "112 India, Ministry of Home Affairs", "telemanas.mohfw.gov.in": "Tele-MANAS, Ministry of Health, India",
    "resus.org.uk": "Resuscitation Council UK", "sja.org.uk": "St John Ambulance (UK)", "nhs.uk": "NHS (UK)",
    "111.wales.nhs.uk": "NHS 111 Wales", "eastamb.nhs.uk": "East of England Ambulance Service", "who.int": "World Health Organization",
    "npcbvi.mohfw.gov.in": "Ministry of Health, India", "ncdc.mohfw.gov.in": "National Centre for Disease Control, India",
    "cpr.heart.org": "American Heart Association", "electricalsafety.qld.gov.au": "Electrical Safety Office, Queensland",
    "pmuy.gov.in": "PM Ujjwala Yojana, India", "pib.gov.in": "Press Information Bureau, India", "emsd.gov.hk": "Government of Hong Kong (EMSD)",
    "portal.ct.gov": "State of Connecticut (PURA)", "cdc.gov": "CDC (USA)", "cdn.ncw.gov.in": "National Commission for Women, India",
    "ncw.gov.in": "National Commission for Women, India", "cdnbbsr.s3waas.gov.in": "Government of India", "indiacode.nic.in": "India Code",
    "rbi.org.in": "Reserve Bank of India", "womensaid.ie": "Women's Aid (Ireland)", "womensaid.org.uk": "Women's Aid (UK)", "gov.uk": "GOV.UK",
    "avonandsomerset.police.uk": "Avon and Somerset Police", "medlineplus.gov": "MedlinePlus (USA)", "healthychildren.org": "American Academy of Pediatrics",
    "chop.edu": "Children's Hospital of Philadelphia", "nemours.org": "Nemours KidsHealth", "india.gov.in": "National Portal of India",
}


def code(text: str) -> str:
    """FNV-1a over the 16-bit units of the text, the same as in web/app.js. Not for security, only to find a text again."""
    data, value = text.encode("utf-16-le"), 0x811C9DC5
    for low, high in zip(data[::2], data[1::2], strict=True):
        value = ((value ^ (low | high << 8)) * 0x01000193) & 0xFFFFFFFF
    return f"{value:08x}"


def publisher(link: str) -> str:
    return PUBLISHERS[urlsplit(link).netloc.removeprefix("www.")]


def steps() -> dict[str, tuple[str, list[str], str]]:
    """Code of a text -> picture, names of the sources, name of the reason. An empty source list means: our own caution."""
    found: dict[str, tuple[str, list[str], str]] = {}
    texts: dict[str, str] = {}

    def add(text: str, names: tuple[str, ...], picture: str = "", reason: tuple[str, str] = ("", "")) -> None:
        key = code(text)
        if texts.setdefault(key, text) != text:
            raise ValueError("two texts have the same code")
        old = found.get(key, ("", [], ""))
        first = [reason[1]] if reason[1] else []  # the source that gives the reason comes first
        links = [name for name in dict.fromkeys([*first, *old[1], *names]) if name in sources.LINKS]
        found[key] = (old[0] or picture, links, old[2] or reason[0])

    for guide, names_of_steps in sources.STEP_SOURCES.items():
        for replies, pictures in ((REPLIES.get(guide, {}), PICTURES), (FOR_THE_USER.get(guide, {}), PICTURES_FOR_THE_USER)):
            for reply in replies.values():
                for number, (text, names) in enumerate(zip(reply.steps, names_of_steps, strict=True)):
                    add(text, names, pictures.get(guide, {}).get(number, ""), REASONS.get(guide, {}).get(number, ("", "")))
    for text in BLEEDING_STEP.values():
        add(text, sources.STEP_SOURCES["road_accident"][2], "press", ("why_press", "S24"))
    for text in STUCK_STEP.values():
        add(text, ("S24", "S1"), "", ("why_stuck", "S24"))
    for text in ROAD_SELF_STEP.values():
        add(text, sources.STEP_SOURCES["road_accident"][3], "", ("why_neck", "S22"))
    for text in LOW_MOOD_STEP.values():
        add(text, ("tele_manas",))
    for reply in HURT_MYSELF.values():
        for text, names in zip(reply.steps, sources.HURT_MYSELF_SOURCES, strict=True):
            add(text, names)
    # "Repeat step 2" becomes "step 3" if another step comes first. It is the same step, with the same source.
    for language in LANGUAGES:
        last = REPLIES["asthma_attack"][language].steps
        for text, names in zip(_guide("asthma_attack")[language]["steps"][1:], sources.STEP_SOURCES["asthma_attack"], strict=True):
            if text not in last:
                add(text, names)
    return found


def yes_or_no() -> list[str]:
    """The codes of all questions that "yes" or "no" can answer."""
    open_ones = questions.OPEN | {"what_happened", "money_time"}
    texts = [*ON_PHONE_QUESTION.values(), *STUCK_QUESTION.values(), *UNDER_ONE_QUESTION.values()]
    for guide, question in core._FIRST_QUESTION.items():
        if question not in open_ones:
            replies = [*REPLIES[guide].values(), *FOR_THE_USER.get(guide, {}).values()]
            texts += [reply.question for reply in replies if reply.question]
    return sorted({code(text) for text in texts})


def content() -> str:
    found = steps()
    used = dict.fromkeys(name for _, names, _ in found.values() for name in names)
    lines = ['"use strict";', "", "// Written by scripts/build_page_data.py. Do not change it by hand.", "// Code of a step -> picture, sources, reason. No source means: our own caution.", "const STEPS = {"]
    lines += [f"  {json.dumps(key)}: {json.dumps([picture, ' '.join(names), reason])}," for key, (picture, names, reason) in sorted(found.items())]
    lines += ["};", "const SOURCES = {"]
    lines += [f"  {json.dumps(name)}: {json.dumps([publisher(sources.LINKS[name]), sources.LINKS[name]])}," for name in used]
    lines += ["};", "// Questions that can be answered with one tap.", f"const YES_OR_NO = new Set({json.dumps(yes_or_no())});", ""]
    return "\n".join(lines)


# Guides that a person can choose without the API. The first five are the choices of the start page, with the sixth below.
# Not here: a small cut, which is no emergency, and guides that need a question first, because they can harm in the wrong case, such as sugar or poisoning.
CHOICES: tuple[IncidentType, ...] = ("road_accident", "medical_emergency", "violence", "domestic_violence", "cyber_fraud")
CLOSER: tuple[ReplyKey, ...] = (
    "heart_attack", "stroke", "choking", "seizure", "burn", "snakebite", "electric_shock", "drowning", "animal_bite",
    "severe_allergy", "asthma_attack", "heatstroke", "head_injury",
)
# Their own steps say when to call. Everything else is treated as critical, so 112 comes first.
NOT_ALWAYS_CRITICAL = {"domestic_violence", "cyber_fraud", "burn", "animal_bite", "head_injury"}
ASK_ABOUT_BREATHING = {"road_accident", "medical_emergency"}


def _guide(key: ReplyKey) -> dict:
    """Exactly what the API would answer for this guide, made by the same functions."""
    urgency: Urgency = "urgent" if key in NOT_ALWAYS_CRITICAL else "critical"
    found: dict = {"urgency": urgency}
    for language in LANGUAGES:
        incident = key if key in CHOICES else "medical_emergency"
        session = core.Session(language=language, incident_type=incident, who="other")
        result = core.Assessment(language, urgency, "right_now", key, session, session, rights=core._rights("", key, session))
        found["contacts"] = [[contact.name, contact.number] for contact in core._contacts(result)]
        found["sources"] = core._source_links(result)
        question = REPLIES[key][language].question if key in ASK_ABOUT_BREATHING else None
        found[language] = {"reply": core._reply_text(result), "steps": [step.text for step in core._steps(result)], "question": question}
    return found


def _hurt_myself() -> dict:
    """"urgent" shows all steps at once, in a calm way. 112 is the first step."""
    links = dict.fromkeys(sources.LINKS[name] for names in sources.HURT_MYSELF_SOURCES for name in names)
    texts = {language: {"reply": reply.text, "steps": list(reply.steps), "question": None} for language, reply in HURT_MYSELF.items()}
    return {"urgency": "urgent", "contacts": [[contact.name, contact.number] for contact in SELF_HARM], "sources": list(links), **texts}


def guides() -> dict[str, dict]:
    return {**{key: _guide(key) for key in CHOICES}, "hurt_myself": _hurt_myself(), **{key: _guide(key) for key in CLOSER}}


def guides_content() -> str:
    lines = ['"use strict";', "", "// Written by scripts/build_page_data.py. Do not change it by hand.", "// Fixed guides, the same as the API would show. They open without internet.", "const GUIDES = {"]
    lines += [f"  {key}: {json.dumps(guide, ensure_ascii=False)}," for key, guide in guides().items()]
    lines += ["};", "// Every helpline of the app: number, name, source, day of the check. For the About page."]
    lines += [f"const ALL_HELPLINES = {json.dumps([[c.number, c.name, c.source, str(c.last_checked)] for c in ALL_CONTACTS])};", ""]
    return "\n".join(lines)


_NOT_COPIED = {"index.html", "sw.js", "fonts/AnekDevanagari.woff2", "fonts/OFL-Anek.txt"}  # "./" is index.html


def worker_content() -> str:
    """sw.js with the list of files, and a version made from all of them. Line ends do not count, because Git changes them."""
    source = WORKER.read_text(encoding="utf-8")
    source = re.sub(r"^const VERSION = .*;$", 'const VERSION = "";', source, flags=re.M)
    files = sorted(file for file in WEB.rglob("*") if file.is_file())
    names = [name for file in files if (name := file.relative_to(WEB).as_posix()) not in _NOT_COPIED]
    source = re.sub(r"^const FILES = .*;$", lambda _: f"const FILES = {json.dumps(['./', *names])};", source, flags=re.M)
    digest = hashlib.sha256(source.encode())
    for file in files:
        if file != WORKER:
            content = file.read_bytes()
            digest.update(content if file.suffix in (".png", ".woff2") else content.replace(b"\r\n", b"\n"))
    return source.replace('const VERSION = "";', f'const VERSION = "{digest.hexdigest()[:12]}";')


if __name__ == "__main__":
    for file, text in ((FILE, content()), (GUIDES_FILE, guides_content())):
        file.write_text(text, encoding="utf-8", newline="\n")
    WORKER.write_text(worker_content(), encoding="utf-8", newline="\n")  # last, because it counts the other files
    print(f"{FILE.name}: {len(steps())} steps, {GUIDES_FILE.name}: {len(guides())} guides, {WORKER.name}: new version")
