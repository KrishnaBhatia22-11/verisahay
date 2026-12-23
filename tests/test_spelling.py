"""Unusual Hinglish spellings may add a danger, but never hide one, and everyday words stay as they are."""

from pathlib import Path

import pytest

from app import rules
from app.spelling import _ENGLISH, _KNOWN, _LEAVE, _REAL_WORDS, _TYPOS, respell
from scripts import score_spelling

FILE = str(Path(__file__).parent / "data" / "spelling.csv")
ROWS = score_spelling.read(FILE)
NOW = score_spelling.missed(FILE)


def test_there_are_60_messages():
    assert len(ROWS) == 60


@pytest.mark.parametrize("name, most", [("original", 0), ("one", 6), ("two", 8), ("three", 18)])
def test_no_more_dangers_are_missed_than_now(name, most):
    assert len(NOW[name]) <= most, NOW[name]


@pytest.mark.parametrize(
    "written, read",
    [("nhi", "nahin"), ("saaans", "saans"), ("sans", "sans"), ("zehar", "zeher"), ("jahar", "zeher"), ("behoshhogaya", "behosh ho gaya"),
     ("girgaya", "gir gaya"), ("galaa", "gala"), ("gass", "gas"), ("silendar", "cylinder")],
)
def test_words(written, read):
    assert respell(f" {written} ") == f" {read} "


@pytest.mark.parametrize(
    "message",
    ["the car battery died again", "I have a lot of work and the moon is bright", "please count the garden chairs", "my gym bag is in the tail of the queue",
     "aaj bahut kaam hai", "mujhe chai aur roti chahiye", "kal school jana hai", "mera naam karan hai"],
)
def test_everyday_messages_are_no_danger(message):
    assert rules.danger_signs(message) == []


@pytest.mark.parametrize(
    "message, sign",
    [("cant breth", "not breathing"), ("he isnt breething", "not breathing"), ("so much blodd", "bleeding"), ("not wakin up", "unconscious"), ("she is unconcious", "unconscious"),
     ("heart atack", "chest pain"), ("chset pain", "chest pain"), ("he is chokking", "strangling or choking"), ("she colapsed", "unconscious"), ("he is bleding a lot", "bleeding"),
     ("he drank posion", "poisoning"), ("i want to commit sucide", "self-harm"), ("having a siezure", "seizure"), ("something stuk in throat", "strangling or choking")],
)
def test_english_typed_in_a_panic(message, sign):
    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    "message",
    ["I heard a threat to raise prices", "my dog is breeding", "we are cooking and walking", "the flood is over and the flowers bloom", "attach the file to the mail",
     "the prison is near the stock market", "burying the pipes in the garden", "he stroked the cat"],
)
def test_real_words_next_to_a_danger_word(message):
    assert rules.danger_signs(message) == []


def test_every_english_word_is_corrected_and_no_real_word_is():
    assert set(_TYPOS.values()) == set(_ENGLISH)
    assert not set(_TYPOS) & (_REAL_WORDS | set(_ENGLISH))
    text = f" {' '.join(sorted(_REAL_WORDS))} "
    assert not set(respell(text).split()) & set(_ENGLISH)


def test_everyday_words_are_not_changed():
    text = f" {' '.join(sorted(_LEAVE - set(_KNOWN)))} "
    assert respell(text) == text


@pytest.mark.parametrize("row", ROWS, ids=lambda row: row["id"])
def test_a_sign_of_the_original_text_is_never_lost(row, monkeypatch):
    with_layer = {name: rules.danger_signs(row[name]) for name in score_spelling.SPELLINGS}
    monkeypatch.setattr(rules, "respell", lambda text: text)
    for name, signs in with_layer.items():
        assert set(rules.danger_signs(row[name])) <= set(signs)


def test_the_report_shows_no_message():
    text = score_spelling.report(FILE)
    assert not [row for row in ROWS if any(row[name] in text for name in score_spelling.SPELLINGS)]
