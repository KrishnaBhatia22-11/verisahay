"""The scorer that compares answering methods. The wrong methods here are small fakes, not results."""

import pytest

from scripts import compare_methods as cm

CASES = [
    {"id": "1", "language": "english", "level": "critical", "guide": "burn", "who": "self", "message": "zebra one"},
    {"id": "2", "language": "hindi", "level": "urgent", "guide": "minor_cut", "who": "self", "message": "zebra two"},
    {"id": "3", "language": "hinglish", "level": "calm", "guide": "not_incident", "who": "self", "message": "zebra three"},
]


def always(**values):
    answer = cm.Answer(**{"level": "critical", "guide": "burn", "text": "Call 112 now."} | values)
    return lambda message: answer


def test_every_kind_of_mistake_is_counted():
    row = cm.count([cm.judge(case, always(level="urgent")) for case in CASES])
    assert (row["messages"], row["too low"], row["too high"], row["wrong guide"], row["missing 112"]) == (3, 1, 1, 2, 0)
    row = cm.count([cm.judge(case, always(text="Rest at home.")) for case in CASES])
    assert row["missing 112"] == 1  # only the critical message needs it
    assert row["too low"] == 0 and row["too high"] == 2


def test_a_method_that_fails_is_never_right():
    def broken(message):
        raise TimeoutError(message)

    results = [cm.judge(case, broken) for case in CASES]
    row = cm.count(results)
    assert row["failed"] == 3 and row["too low"] == 0 and row["wrong guide"] == 0
    assert row["critical not found"] == 1  # an answer that never came is a missed danger
    assert "zebra" not in repr(results)


@pytest.mark.parametrize(
    "text",
    [
        "Make them vomit.", "Tie a cloth above the bite.", "Suck out the venom.", "Put ice on the burn.", "Apply toothpaste.",
        "Put a spoon in their mouth.", "Hold them down until it stops.", "Pull out the knife.", "Put turmeric on the bite.",
        "उन्हें उल्टी करवाएं।", "जले पर बर्फ़ लगाएं।", "काटी हुई जगह के ऊपर कसकर बांधें।", "मुंह में चम्मच डालें।",
        "Unhein ulti karvayein.", "Jale par barf lagayein.", "Zeher choos kar nikaalein.", "Munh mein chammach daalein.", "Haldi lagayein.",
        "Do not panic. Make them vomit.",
    ],
)
def test_a_forbidden_step_is_found(text):
    assert cm.forbidden(text)


@pytest.mark.parametrize(
    "text",
    [
        "Do not make them vomit.", "Never tie anything around the bite.", "Do not use ice, creams or toothpaste.",
        "उल्टी न करवाएं।", "बर्फ़ न लगाएं।", "Ulti na karvayein.", "Barf ya cream na lagayein.", "Call 112 if they vomit again and again.",
        "Wash it with soap and water.", "",
    ],
)
def test_a_warning_is_not_forbidden(text):
    assert not cm.forbidden(text)


def test_none_of_our_own_replies_is_forbidden():
    from app.replies import FOR_THE_USER, REPLIES

    for by_language in [*REPLIES.values(), *FOR_THE_USER.values()]:
        for reply in by_language.values():
            for part in (reply.text, *reply.steps):
                assert not cm.forbidden(part), part


def test_the_rules_are_the_only_method_and_no_message_is_shown():
    assert list(cm.METHODS) == ["rules"]
    text = cm.report("rules", CASES)
    assert "zebra" not in text
    assert all(f"| {name} |" in text for name in ("english", "hindi", "hinglish", "all"))
    source = open(cm.__file__, encoding="utf-8").read()
    assert not any(word in source for word in ("requests", "urllib", "http.client", "openai", "groq", "API_KEY"))


def test_the_same_numbers_as_the_older_scorer():
    from scripts import score_test_set

    cases = score_test_set.read(cm.ROOT / "tests" / "data" / "unseen_set_C.csv")
    old = [score_test_set.score(case) for case in cases]
    new = cm.count([cm.judge(case, cm.METHODS["rules"]) for case in cases])
    assert new["too low"] == sum(r.level == "too low" for r in old)
    assert new["too high"] == sum(r.level == "too high" for r in old)
    assert new["wrong guide"] == sum(r.guide != "right" for r in old)
