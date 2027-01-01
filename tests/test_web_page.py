"""The page in web/. These are checks of the files. test_page_in_browser.py uses the page in a real browser."""

import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

from app import core
from app.contacts import ALL_CONTACTS, EMERGENCY
from app.main import DEFAULT_ORIGINS
from app.replies import FOR_THE_USER, NOTICE, REPLIES, RIGHTS_LABEL
from app.schemas import MAX_MESSAGE_LENGTH
from scripts import build_page_data

WEB = Path(__file__).parent.parent / "web"
HTML, SCRIPT, TEXTS, STYLE, STEPS = ((WEB / name).read_text(encoding="utf-8") for name in ("index.html", "app.js", "texts.js", "style.css", "steps.js"))
PICTURES = {picture for picture, _, _ in build_page_data.steps().values() if picture}
PARTS = dict(re.findall(r"^  (english|hindi|hinglish): \{\n(.*?)^  \},$", TEXTS.split("const HELPLINES")[0], re.S | re.M))
WORDS = {name: dict(re.findall(r'^    (\w+): "(.*)",$', part, re.M)) for name, part in PARTS.items()}


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        self.found.append((tag, dict(attrs)))


def tags(name=None):
    parser = Tags()
    parser.feed(HTML)
    return [attrs for tag, attrs in parser.found if name in (tag, None)]


def test_every_text_is_there_in_three_languages():
    assert set(WORDS) == {"english", "hindi", "hinglish"}
    assert set(WORDS["english"]) == set(WORDS["hindi"]) == set(WORDS["hinglish"])
    assert all(text.strip() for words in WORDS.values() for text in words.values())
    used = {attrs["data-t"] for attrs in tags() if "data-t" in attrs} | set(re.findall(r'(?:\bt|say)\("(\w+)"\)', SCRIPT))
    used |= {attrs["data-label"] for attrs in tags() if "data-label" in attrs} | set(re.findall(r"\bwords\.(\w+)", SCRIPT))
    used |= {reason for _, _, reason in build_page_data.steps().values() if reason}
    used |= {f"{start}{topic['data-topic']}" for topic in tags("button") if "data-topic" in topic for start in ("", "ask_")}
    assert used <= set(WORDS["english"])
    used |= set(re.findall(r'"(\w+)"', SCRIPT)) | {"ai_note"}  # some names are chosen first: say(offline ? "offline" : "failed")
    assert set(WORDS["english"]) <= used  # no text is left over


def test_the_html_starts_with_the_english_texts():
    for key, text in re.findall(r'data-t="(\w+)"(?: hidden)?>([^<]+)<', HTML):
        assert text == WORDS["english"][key]


def test_112_is_the_only_number_and_works_without_the_api():
    assert EMERGENCY in ALL_CONTACTS and EMERGENCY.number == "112"
    assert set(re.findall(r"\d{3,}", TEXTS)) == {EMERGENCY.number, str(MAX_MESSAGE_LENGTH)}
    assert set(re.findall(r"tel:(\d+)", HTML)) == {EMERGENCY.number}
    first_link = tags("a")[0]
    assert first_link["href"] == "tel:112" and "call-112" in first_link["class"]
    for words in WORDS.values():
        assert all("112" in words[key] for key in ("call", "checking", "slow", "failed", "offline", "too_many"))


def test_it_says_that_nobody_reviewed_it_and_nobody_was_called():
    assert "Not reviewed by a doctor or lawyer" in WORDS["english"]["label"] and "cannot call anyone" in WORDS["english"]["label"]
    assert "समीक्षा नहीं" in WORDS["hindi"]["label"] and "sameeksha nahin" in WORDS["hinglish"]["label"]
    assert "answer.notice" in SCRIPT and set(NOTICE) == set(WORDS)
    assert not re.search(r"verified|medically reviewed", HTML + TEXTS + SCRIPT, re.I)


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
    for word in ("localStorage", "sessionStorage", "indexedDB", "cookie =", "pushState", "replaceState", "caches", "serviceWorker", "console.",
                 "innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval(", "new Function"):
        assert word not in SCRIPT + TEXTS + HTML + STEPS, word
    assert 'credentials: "omit"' in SCRIPT and 'cache: "no-store"' in SCRIPT
    assert next(a for a in tags("textarea"))["autocomplete"] == "off"


def test_no_script_style_font_or_picture_from_outside():
    for attrs in tags():
        assert not re.match(r"(?:https?:)?//", attrs.get("src") or attrs.get("href") or ""), attrs
        assert not any(name == "style" or name.startswith("on") for name in attrs)
    assert not re.search(r"https?:|//|@import", re.sub(r"/\*.*?\*/", "", STYLE, flags=re.S))
    for file in (WEB / "art").glob("*.svg"):
        assert not re.search(r"<script|\son\w+=|href=", file.read_text(encoding="utf-8")), file.name
    assert set(re.findall(r'"(https?://[^"]+)"', SCRIPT)) == {"https://www.google.com/"}  # only the way out


def test_the_policy_and_the_api_address_fit_together():
    metas = tags("meta")
    policy = next(a["content"] for a in metas if a.get("http-equiv") == "Content-Security-Policy")
    api = next(a["content"] for a in metas if a.get("name") == "api")
    assert policy.startswith("default-src 'none'") and f"connect-src {api};" in policy
    assert "unsafe" not in policy and "*" not in policy
    assert "http://localhost:5173" in DEFAULT_ORIGINS


def test_every_file_that_is_used_exists():
    names = [a.get("src") or a.get("href") for a in tags() if a.get("src") or a.get("href")]
    names += [f"art/{name}.svg" for name in PICTURES]
    names += re.findall(r'"(art/[\w-]+\.svg)"', SCRIPT) + re.findall(r'url\("([^"]+)"\)', STYLE)
    assert not [name for name in names if not name.startswith("tel:") and not (WEB / name).is_file()]


@pytest.mark.parametrize("folder, ending", [("fonts", ".woff2"), ("art", ".svg")])
def test_no_file_is_left_over(folder, ending):
    everything = HTML + SCRIPT + STYLE + "".join(f"art/{name}.svg " for name in PICTURES)
    assert not [file.name for file in (WEB / folder).glob(f"*{ending}") if f"{folder}/{file.name}" not in everything]
    assert len(list((WEB / "fonts").glob("OFL-*.txt"))) == 1  # both files are the one font family Anek


def test_labels_for_screen_readers():
    ids = {a["id"] for a in tags() if "id" in a}
    for attrs in tags():
        for name in ("aria-labelledby", "aria-describedby", "for"):
            assert attrs.get(name, "message") in ids
    assert all("alt" in a and a.get("width") for a in tags("img"))
    assert next(a for a in tags("html"))["lang"] == "en"


def test_the_topics_are_incident_types_of_the_api():
    topics = {a["data-topic"] for a in tags("button") if "data-topic" in a}
    assert topics == set(core.BY_INCIDENT) - {"unknown"}


# --- pictures, sources and reasons of the steps


def test_the_list_of_steps_is_up_to_date():
    assert STEPS == build_page_data.content(), "run: python -m scripts.build_page_data"


def test_every_fixed_step_has_an_entry_in_the_list():
    known = build_page_data.steps()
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


def test_the_ai_is_off_until_the_user_ticks_the_box():
    box = next(a for a in tags("input"))
    assert box["type"] == "checkbox" and "checked" not in box and box["aria-describedby"] == "ai-about" and box["autocomplete"] == "off"
    assert re.findall(r"\.checked = (.*);", SCRIPT) == ["false"]  # the script can only switch it off
    assert SCRIPT.count("allow_ai") == 1 and "aiIsOn() ? { ...body, allow_ai: true } : body" in SCRIPT
    assert SCRIPT.count("chatBody") == 2 and 'post("/v1/chat", chatBody,' in SCRIPT and 'post("/v1/triage", body,' in SCRIPT


def test_the_choice_says_what_happens_with_the_message():
    india = {"english": "This demo is for people in India.", "hindi": "यह डेमो भारत में मौजूद लोगों के लिए है।", "hinglish": "Yeh demo Bharat mein maujood logon ke liye hai."}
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
    assert '!byId("ai-choice").hidden && byId("ai").checked' in SCRIPT
    # Nothing waits for this request, and a failure leaves the choice hidden.
    assert "await askForAi" not in SCRIPT and "await fetch(`${API}/v1/health`" not in SCRIPT
    assert SCRIPT.rstrip().endswith("askForAi();")
