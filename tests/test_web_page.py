"""The page in web/. These are checks of the files. test_page_in_browser.py uses the page in a real browser."""

import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

from app import core, page
from app.contacts import ALL_CONTACTS, EMERGENCY, SELF_HARM
from app.main import DEFAULT_ORIGINS
from app.replies import FOR_THE_USER, HURT_MYSELF, REPLIES, RIGHTS_LABEL
from app.schemas import MAX_MESSAGE_LENGTH
from scripts import build_page_data
from tests.test_chat import client

WEB = Path(__file__).parent.parent / "web"
NAMES = ("index.html", "about.html", "app.js", "common.js", "place.js", "about.js", "sw.js", "texts.js", "about-texts.js", "style.css", "steps.js", "guides.js")
HTML, ABOUT, APP, COMMON, PLACE, ABOUT_JS, WORKER, TEXTS, ABOUT_TEXTS, STYLE, STEPS, GUIDES = ((WEB / name).read_text(encoding="utf-8") for name in NAMES)
SCRIPT = APP + COMMON + PLACE  # what runs on the start page
PICTURES = {picture for picture, _, _ in build_page_data.steps().values() if picture}
PARTS = dict(re.findall(r"^  (english|hindi|hinglish): \{\n(.*?)^  \},$", TEXTS.split("const HELPLINES")[0], re.S | re.M))
WORDS = {name: dict(re.findall(r'^    (\w+): "(.*)",$', part, re.M)) for name, part in PARTS.items()}
ABOUT_PARTS = dict(re.findall(r"^Object\.assign\(TEXTS\.(\w+), \{\n(.*?)^\}\);$", ABOUT_TEXTS, re.S | re.M))
ABOUT_WORDS = {name: dict(re.findall(r'^  (\w+): "(.*)",$', part, re.M)) for name, part in ABOUT_PARTS.items()}
FOOT = {
    "english": "First steps from published sources. Not reviewed by a doctor. In danger, call 112.",
    "hindi": "पहले कदम प्रकाशित स्रोतों से। किसी डॉक्टर ने समीक्षा नहीं की है। खतरे में 112 पर कॉल करें।",
    "hinglish": "Pehle kadam prakashit sources se. Kisi doctor ne sameeksha nahin ki hai. Khatre mein 112 par call karein.",
}


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        self.found.append((tag, dict(attrs)))


def tags(name=None, html=HTML):
    parser = Tags()
    parser.feed(html)
    return [attrs for tag, attrs in parser.found if name in (tag, None)]


def test_every_text_is_there_in_three_languages():
    for found in (WORDS, ABOUT_WORDS):
        assert set(found) == {"english", "hindi", "hinglish"}
        assert set(found["english"]) == set(found["hindi"]) == set(found["hinglish"])
        assert all(text.strip() for words in found.values() for text in words.values())
    both = [*tags(), *tags(html=ABOUT)]
    used = {attrs[name] for attrs in both for name in ("data-t", "data-label", "data-example", "data-topic") if name in attrs}
    used |= set(re.findall(r'(?:\bt|say|sayPlace)\("(\w+)"\)', SCRIPT + ABOUT_JS)) | set(re.findall(r"\bwords\.(\w+)", SCRIPT))
    used |= {reason for _, _, reason in build_page_data.steps().values() if reason} | set(build_page_data.guides())
    used |= {f"ask_{key}" for key in build_page_data.guides() if key not in build_page_data.ASK_ABOUT_BREATHING and key not in build_page_data.CLOSER}
    known = set(WORDS["english"]) | set(ABOUT_WORDS["english"])
    assert used <= known
    used |= set(re.findall(r'"(\w+)"', SCRIPT)) | {"ai_note"}  # some names are chosen first: say(offline ? "offline" : "failed")
    assert known <= used  # no text is left over


def test_the_html_starts_with_the_english_texts():
    found = re.findall(r'data-t="(\w+)"[^>]*>([^<]+)<', HTML + ABOUT)
    assert len(found) > 60
    for key, text in found:
        assert text == {**WORDS["english"], **ABOUT_WORDS["english"]}[key]


@pytest.mark.parametrize("html", [HTML, ABOUT], ids=["start", "about"])
def test_the_helplines_are_part_of_every_page(html):
    """Fixed in the file: they need no script, no internet, no answer, and do not depend on what was understood."""
    top = html.split('<header class="top">')[1].split("</header>")[0]
    assert re.findall(r'href="tel:(\d+)"><strong>(\d+)</strong>', top) == [("112", "112"), ("108", "108"), ("1098", "1098")]
    assert {"112", "108", "1098"} <= {contact.number for contact in ALL_CONTACTS}
    first_link = tags("a", html)[0]
    assert first_link["href"] == "tel:112" and "call-112" in first_link["class"]
    assert not re.search(r"hidden|disabled", top)
    assert "position: sticky" in re.search(r"^\.top \{(.*?)\}", STYLE, re.S | re.M)[1]
    assert not re.search(r"\.(?:top|line|call-112)\b[^{}]*\{[^}]*display: none", STYLE)  # no state hides them


def test_every_number_on_the_page_is_a_checked_helpline():
    numbers = {contact.number for contact in ALL_CONTACTS}
    written = " ".join(text for words in [*WORDS.values(), *ABOUT_WORDS.values()] for text in words.values())
    assert set(re.findall(r"\d{3,}", written)) <= numbers | {str(MAX_MESSAGE_LENGTH)}
    assert {number for _, contacts in re.findall(r'"(contacts)": (\[\[.*?\]\])', GUIDES) for _, number in json.loads(contacts)} <= numbers
    for words in WORDS.values():
        assert all("112" in words[key] for key in ("call", "checking", "slow", "failed", "offline", "too_many", "foot", "place_wait"))


def test_nothing_is_called_by_itself():
    """A number is only ever a link that a person taps."""
    assert set(re.findall(r".*tel:.*", SCRIPT + ABOUT_JS)) and not re.search(r"location\s*=|location\.href|window\.open|\.click\(\)", SCRIPT + ABOUT_JS)
    assert re.findall(r"location\.(?:assign|replace)\((.*?)\)", SCRIPT + ABOUT_JS) == ["link.href", "HIDE_TO"]
    assert {a["data-page"] for a in [*tags("a"), *tags("a", ABOUT)] if "data-page" in a} == {"about.html", "./"}  # the only links that "link.href" can be
    assert "Nobody has been called yet" in WORDS["english"]["call_touch"] and "Nobody has been called yet" in WORDS["english"]["call_mouse"]
    assert "words.call_mouse : words.call_touch" in APP


def test_one_calm_line_instead_of_many_warnings():
    for language, foot in FOOT.items():
        assert WORDS[language]["foot"] == foot
        for key, text in WORDS[language].items():
            if not key.startswith(("ai", "privacy_ai")):
                assert not re.search(r"made.?up|test version|reviewed|demo|काल्पनिक|टेस्ट वर्ज़न|समीक्षा|डेमो|kaalpanik|sameeksha", text.replace(foot, ""), re.I), key
    for html in (HTML, ABOUT):
        assert html.count(FOOT["english"]) == 1
    assert "answer.notice" not in SCRIPT and 'href="about.html"' in HTML
    assert not re.search(r"verified|medically reviewed|safe to use", HTML + TEXTS + SCRIPT + ABOUT + ABOUT_TEXTS, re.I)
    assert not re.search(r"\bbob\b|बॉब", HTML + TEXTS + SCRIPT + ABOUT + ABOUT_TEXTS + STYLE, re.I)


def test_the_about_page_keeps_every_limit():
    words = ABOUT_WORDS["english"]
    everything = " ".join(words.values())
    for part in ("not a service for real emergencies", "more than half of the critical ones too low", "No doctor, lawyer or native speaker", "never calls anyone",
                 "Nobody has test-called", "108 may not work in every state", "Not yet on a real phone", "not independent", "up to 60 minutes", "may keep them",
                 "the history of your browser", "location service", "clipboard", "sees its icon"):
        assert part in everything, part


def test_the_about_page_shows_the_measured_results_unchanged():
    shown = dict(re.findall(r'<tr><td data-t="(r_\w+)">[^<]+</td><td class="number">([^<]+)</td></tr>', ABOUT))
    abuse = json.loads((WEB.parent / "tests/data/abuse_indirect_40.first_score.json").read_text(encoding="utf-8"))
    assert shown["r_abuse"] == f"{abuse['found']} / {abuse['abuse']}"
    readme = re.sub(r"\s+", " ", (WEB.parent / "README.md").read_text(encoding="utf-8"))
    for key, text in {
        "r_b": "14 of 25 critical messages were too low in set B", "r_c": "15 of 26 in set C", "r_rules": "| Rules alone | 6 of 30 | 20 of 60 |", "r_ai": "| Rules and AI | 0 of 30 | 24 of 60 |",
        "r_high": "| 20 of 60 | 41 of 60 |", "r_high_ai": "| 24 of 60 | 44 of 60 |", "r_public": "27 of 49 conversations found", "r_public_alarm": "7 false alarms in 141",
    }.items():
        assert text in readme and re.sub(" (?:of|false alarms in) ", " / ", text).count(shown[key]) == 1, key
    assert "One of 20 attacks on the real model worked" in readme and shown["r_attack"] == "1 / 20"
    assert shown["r_abuse_tuned"] == "32 / 32" and "not a fair score" in ABOUT_WORDS["english"]["r_abuse_tuned"]
    assert shown["r_children"] == abuse["hurt_children"][:6].replace(" of ", " / ")
    assert "| **First score**, before any change | 43 of 80 |" in readme and shown["r_a"] == "43 / 80"
    assert "so not a fair score | 64 of 80 |" in readme and shown["r_a_tuned"] == "64 / 80"
    assert len(shown) == 14


def test_it_finds_the_lines_about_rights():
    for language, label in RIGHTS_LABEL.items():
        assert label.startswith(WORDS[language]["rights"]) and label.endswith(": ") and label.count(": ") == 1


def test_a_phone_number_never_breaks_into_two_lines():
    # At 320 px the page once showed "10 / 2" for the ambulance.
    rule = re.search(r"^\.contact strong \{([^}]*)\}", STYLE, re.M)[1]
    assert "white-space: nowrap" in rule and "flex: none" in rule


def test_every_helpline_has_a_name_in_hindi():
    part = re.search(r"^const HELPLINES = \{\n(.*?)^\};$", TEXTS, re.S | re.M)[1]
    names = dict(re.findall(r'^    "(.+?)": "(.+)",$', part.split("hindi: {")[1].split("  },")[0], re.M))
    assert set(names) == {contact.name for contact in ALL_CONTACTS}
    assert all(re.search("[\u0900-\u097f]", name) for name in names.values())
    # "Tele-MANAS" alone tells nobody what it is for.
    assert part.count('"Tele-MANAS": "') == 3


def test_a_long_message_is_never_cut_in_silence():
    assert "maxlength" not in next(iter(tags("textarea")))
    assert f"MOST_LETTERS = {MAX_MESSAGE_LENGTH};" in SCRIPT
    assert all("2000" in words["too_long"] and "112" in words["too_long"] for words in WORDS.values())


def test_nothing_is_saved_and_nothing_can_run_as_code():
    for word in ("localStorage", "sessionStorage", "indexedDB", "cookie =", "pushState", "replaceState", "console.",
                 "innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
        assert word not in SCRIPT + TEXTS + HTML + STEPS + GUIDES + ABOUT + ABOUT_JS + ABOUT_TEXTS + WORKER, word
    assert 'credentials: "omit"' in APP and 'cache: "no-store"' in APP
    assert next(a for a in tags("textarea"))["autocomplete"] == "off"
    assert "caches" not in APP + PLACE + ABOUT_JS and re.findall(r"caches\.(\w+)", COMMON) == ["keys", "delete"]  # the page itself only deletes


def test_the_privacy_line_is_only_what_is_true():
    """That the server keeps and logs no message is proved by test_privacy_proof_in_process and ..._on_a_real_server."""
    assert WORDS["english"]["privacy"] == "Don't write names or numbers. Your messages are not saved."
    assert "सेव नहीं" in WORDS["hindi"]["privacy"] and "save nahin" in WORDS["hinglish"]["privacy"]
    assert 'on ? "privacy_ai" : "privacy"' in APP  # with the AI on, the line says something else


# --- the place


def test_the_place_is_never_sent_stored_or_asked_for_without_a_tap():
    assert not re.search(r"fetch|post\(|XMLHttp|sendBeacon|\bAPI\b|sendMessage|Storage|caches|setInterval|watchPosition", PLACE)
    assert SCRIPT.count("getCurrentPosition") == 1 and "geolocation" not in APP + COMMON
    assert re.findall(r".*askForPlace.*", SCRIPT) == ["function askForPlace() {", 'byId("place-ask").addEventListener("click", askForPlace);']
    assert "latitude" not in APP + COMMON and "coords" not in APP + COMMON
    assert page.HEADERS["Permissions-Policy"].count("geolocation=(self)") == 1


# --- the offline copy


def test_the_offline_copy_is_up_to_date():
    assert WORKER == build_page_data.worker_content(), "run: python -m scripts.build_page_data"


def test_the_offline_copy_holds_only_files_of_the_page():
    files = json.loads(re.search(r"^const FILES = (.*);$", WORKER, re.M)[1])
    assert "./" in files and "about.html" in files and "guides.js" in files and "sw.js" not in files
    assert all(name == "./" or (WEB / name).is_file() for name in files)
    assert {f"art/{name}.svg" for name in PICTURES} <= set(files)
    assert 'if (event.request.method !== "GET") return;' in WORKER and "v1" not in WORKER
    assert WORKER.count(".put(") == 2  # the list, and the large font from LATER


def test_it_can_be_installed():
    found = json.loads((WEB / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert found["display"] == "standalone" and found["start_url"] == "./"
    assert {(icon["sizes"], icon.get("purpose")) for icon in found["icons"]} >= {("192x192", None), ("512x512", None), ("512x512", "maskable")}
    for icon in found["icons"]:
        picture = (WEB / icon["src"]).read_bytes()
        assert picture[:4] == b"\x89PNG" and "x".join(str(int.from_bytes(picture[at:at + 4], "big")) for at in (16, 20)) == icon["sizes"]


def test_no_script_style_font_or_picture_from_outside():
    for attrs in [*tags(), *tags(html=ABOUT)]:
        address = attrs.get("src") or attrs.get("href") or ""
        assert not re.match(r"(?:https?:)?//", address) or address == "https://github.com/KrishnaBhatia22-11/verisahay", attrs
        assert not any(name == "style" or name.startswith("on") for name in attrs)
    assert not re.search(r"https?:|//|@import", re.sub(r"/\*.*?\*/", "", STYLE, flags=re.S))
    for file in (WEB / "art").glob("*.svg"):
        assert not re.search(r"<script|\son\w+=|href=", file.read_text(encoding="utf-8")), file.name
    assert set(re.findall(r'"(https?://[^"]+)"', SCRIPT + ABOUT_JS + WORKER)) == {"https://www.google.com/"}  # only the way out
    assert re.findall(r"`(https?://[^`]+)`", SCRIPT + ABOUT_JS + WORKER) == ["https://www.google.com/maps?q=${latitude.toFixed(5)},${longitude.toFixed(5)}"]  # a link, only opened by a tap


def test_the_policy_and_the_api_address_fit_together():
    metas = tags("meta")
    policy = next(a["content"] for a in metas if a.get("http-equiv") == "Content-Security-Policy")
    api = next(a["content"] for a in metas if a.get("name") == "api")
    assert policy.startswith("default-src 'none'") and f"connect-src {api};" in policy
    assert "unsafe" not in policy and "*" not in policy
    assert "http://localhost:5173" in DEFAULT_ORIGINS


def test_every_file_that_is_used_exists():
    names = [a.get("src") or a.get("href") for a in [*tags(), *tags(html=ABOUT)] if a.get("src") or a.get("href")]
    names += [f"art/{name}.svg" for name in PICTURES]
    names += re.findall(r'"(art/[\w-]+\.svg)"', SCRIPT) + re.findall(r'url\("([^"]+)"\)', STYLE)
    assert not [name for name in names if not name.startswith(("tel:", "https://github.com/")) and name != "./" and not (WEB / name).is_file()]


@pytest.mark.parametrize("folder, ending", [("fonts", ".woff2"), ("art", ".svg"), ("art", ".png")])
def test_no_file_is_left_over(folder, ending):
    everything = HTML + SCRIPT + STYLE + (WEB / "manifest.webmanifest").read_text(encoding="utf-8") + "".join(f"art/{name}.svg " for name in PICTURES)
    assert not [file.name for file in (WEB / folder).glob(f"*{ending}") if f"{folder}/{file.name}" not in everything]
    assert len(list((WEB / "fonts").glob("OFL-*.txt"))) == 1  # both files are the one font family Anek


@pytest.mark.parametrize("html", [HTML, ABOUT], ids=["start", "about"])
def test_labels_for_screen_readers(html):
    ids = [a["id"] for a in tags(html=html) if "id" in a]
    assert len(ids) == len(set(ids))
    for attrs in tags(html=html):
        for name in ("aria-labelledby", "aria-describedby", "aria-controls", "for"):
            assert name not in attrs or attrs[name] in ids
    assert all("alt" in a and a.get("width") for a in tags("img", html))
    assert next(a for a in tags("html", html))["lang"] == "en" and len(tags("h1", html)) == 1


# --- the choices and the fixed guides


def test_the_choices_are_incident_types_of_the_api_and_one_of_our_own():
    topics = [a["data-topic"] for a in tags("button") if "data-topic" in a]
    assert topics == [*build_page_data.CHOICES, "hurt_myself"]
    assert set(build_page_data.CHOICES) == set(core.BY_INCIDENT) - {"unknown"}
    assert WORDS["english"]["violence"] == "Attack or threat"


def test_the_guides_for_no_internet_are_up_to_date():
    assert GUIDES == build_page_data.guides_content(), "run: python -m scripts.build_page_data"


@pytest.mark.parametrize("language", ["english", "hindi", "hinglish"])
@pytest.mark.parametrize("key", build_page_data.CLOSER)
def test_a_closer_choice_and_the_api_agree(key, language):
    """The page shows its own copy at once, and sends the name of the choice with the next message. The API must understand it."""
    guide = build_page_data.guides()[key]
    body = {"message": WORDS[language][key] + ". ok", "language": language, "incident_type": "medical_emergency"}
    steps = [step["text"] for step in client.post("/v1/chat", json=body).json()["steps"]]
    urgency = client.post("/v1/triage", json=body).json()["urgency"]
    if key == "asthma_attack":  # without more danger signs the API leaves out "call 112 first". The page does not know them, so it keeps it
        assert steps[:3] == guide[language]["steps"][1:4] and "112" in guide[language]["steps"][0] and guide["urgency"] == "critical"
    elif urgency == guide["urgency"]:
        assert steps == guide[language]["steps"]
    else:  # never lower than the page, and still the same guide
        assert urgency == "critical" and set(guide[language]["steps"][1:]) <= set(steps)


@pytest.mark.parametrize("language", ["english", "hindi", "hinglish"])
def test_the_sixth_choice_is_understood_by_the_api(language):
    for tail in ("", ". I feel so tired", ". ok"):
        body = {"message": WORDS[language]["hurt_myself"] + tail, "language": language}
        found = client.post("/v1/chat", json=body).json()
        assert "14416" in {contact["number"] for contact in found["contacts"]} and client.post("/v1/triage", json=body).json()["urgency"] == "critical"


def test_the_sixth_choice_is_gentle_and_only_text():
    button = HTML.split('data-topic="hurt_myself"')[1].split("</button>")[0]
    assert "<img" not in button
    known = build_page_data.steps()
    guide = build_page_data.guides()["hurt_myself"]
    assert [number for _, number in guide["contacts"]] == [contact.number for contact in SELF_HARM] and guide["contacts"][0][1] == "112"
    for language, reply in HURT_MYSELF.items():
        assert guide[language]["steps"] == list(reply.steps) and "112" in reply.steps[0] and "14416" in reply.steps[1]
        for text in reply.steps:
            assert known[build_page_data.code(text)][0] == "" or not known[build_page_data.code(text)][0]
        everything = " ".join((reply.text, *reply.steps, WORDS[language]["hurt_myself"], WORDS[language]["ask_hurt_myself"]))
        assert not re.search(r"knife|pill|poison|rope|hang|cut|jump|suicid|चाकू|गोली|ज़हर|रस्सी|फांसी|आत्महत्या|chaaku|goli|zeher|rassi|phaansi|aatmahatya", everything, re.I)


@pytest.mark.parametrize("language", ["english", "hindi", "hinglish"])
def test_no_means_not_breathing_for_the_api(language):
    for topic in build_page_data.ASK_ABOUT_BREATHING:
        body = {"message": WORDS[language]["not_awake"], "language": language, "incident_type": topic}
        assert client.post("/v1/triage", json=body).json()["urgency"] == "critical"
        steps = " ".join(step["text"] for step in client.post("/v1/chat", json=body).json()["steps"]).lower()
        assert re.search(r"not breathing normally|ठीक से सांस नहीं|theek se saans nahin", steps)


# --- pictures, sources and reasons of the steps


def test_the_list_of_steps_is_up_to_date():
    assert STEPS == build_page_data.content(), "run: python -m scripts.build_page_data"


def test_every_fixed_step_has_an_entry_in_the_list():
    known = build_page_data.steps()
    for guide in build_page_data.guides().values():
        assert not [text for language in WORDS for text in guide[language]["steps"] if build_page_data.code(text) not in known and not text.startswith(RIGHTS_LABEL[language])]
    for guides in (REPLIES, FOR_THE_USER):
        for guide, replies in guides.items():
            if guide in ("unknown", "refusal", "refusal_harm"):  # only "call 112 in danger". There is nothing to explain
                continue
            assert not [text for reply in replies.values() for text in reply.steps if build_page_data.code(text) not in known]


def test_the_numbers_in_the_pictures_are_real_helplines():
    found = {number for file in (WEB / "art").glob("*.svg") for number in re.findall(r">\s*(\d{3,})\s*<", file.read_text(encoding="utf-8"))}
    assert found <= {contact.number for contact in ALL_CONTACTS}


def test_there_are_no_pictures_for_violence_at_home_self_harm_and_children():
    for guide in ("domestic_violence", "domestic_violence_witness", "self_harm", "child_abuse"):
        assert guide in REPLIES and guide not in build_page_data.PICTURES


def test_a_reason_always_has_its_source():
    for picture, names, reason in build_page_data.steps().values():
        assert not reason or names
    assert all(link.startswith("https://") for link in re.findall(r'"(http[^"]+)"', STEPS))


def test_only_a_voice_of_the_device_reads_aloud():
    assert "filter((voice) => voice.localService)" in SCRIPT  # other voices send the text to a server


# --- the choice about the AI


def test_the_ai_is_off_until_the_user_agrees():
    assert re.findall(r"aiAgreed = (.*?);", APP) == ["false", "false", "agreed", "false"]
    assert re.findall(r"answerAi\((\w+)\)", APP) == ["agreed", "true", "false"]
    assert 'byId("ai-yes").addEventListener("click", () => answerAi(true));' in APP
    assert '<div id="ai-ask" hidden>' in HTML  # the question opens with a tap, and explains before it asks
    panel = HTML.split('id="ai-ask"')[1].split('id="ai-no"')[0]
    assert panel.index('data-t="ai_about"') < panel.index('id="ai-yes"')
    assert APP.count("allow_ai") == 1 and "aiIsOn() ? { ...body, allow_ai: true } : body" in APP
    assert APP.count("chatBody") == 2 and 'post("/v1/chat", chatBody,' in APP and 'post("/v1/triage", body,' in APP


def test_the_choice_says_what_happens_with_the_message():
    india = {"english": "only in India", "hindi": "सिर्फ़ भारत में", "hinglish": "sirf Bharat mein"}
    assert all(sentence in WORDS[language]["ai_about"] for language, sentence in india.items())
    needed = {
        "english": ("sent to Google", "may keep it", "people there may read it", "not names", "made-up", "18 or older", "without AI"),
        "hindi": ("Google को भेजा", "रख सकता", "पढ़ सकते", "नाम या जगह नहीं", "काल्पनिक", "18 साल", "AI के बिना"),
        "hinglish": ("Google ko bheja", "rakh sakta", "padh sakte", "naam ya jagah nahin", "kaalpanik", "18 saal", "AI ke bina"),
    }
    for language, parts in needed.items():
        assert not [part for part in parts if part not in WORDS[language]["ai_about"]]
        assert "Google" in WORDS[language]["privacy_ai"] and "Google" not in WORDS[language]["privacy"]
        assert "AI" in WORDS[language]["ai_note"]
    assert 'if (answer.ai_used) add(side, "p", TEXTS[answer.language].ai_note, "ai-note");' in SCRIPT


def test_the_choice_is_hidden_until_the_api_says_that_there_is_an_ai():
    assert '<div class="ai" id="ai-choice" hidden>' in HTML
    assert SCRIPT.count("ai_available === true") == 1  # "yes", 1 or a missing field is not enough
    assert 'return aiAgreed && !byId("ai-choice").hidden;' in APP
    # Nothing waits for this request, and a failure leaves the choice hidden.
    assert "await askForAi" not in SCRIPT and "await fetch(`${API}/v1/health`" not in SCRIPT
    assert re.search(r"^askForAi\(\);$", APP, re.M)
