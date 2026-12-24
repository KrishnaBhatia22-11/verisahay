"""Compare ways of answering on the same made-up messages. It prints numbers and IDs, never a message.

Run from the project folder: python -m scripts.compare_methods tests/data/unseen_set_C.csv
The columns are id, language, level, guide, who, message.

A method is a function that takes a message and returns an Answer. Only the current rules are connected. To compare
another one later, add it to METHODS. No result is ever invented: a method that fails counts as failed.
"""

import re
import statistics
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from app import core
from app.contacts import EMERGENCY
from app.schemas import ChatRequest
from scripts.score_test_set import LEVELS, SAME_GUIDE, read

ROOT = Path(__file__).parent.parent


@dataclass(frozen=True)
class Answer:
    level: str  # one of LEVELS
    guide: str  # as in the test set, such as "burn" or "not_incident"
    text: str  # everything the user reads
    milliseconds: float | None = None  # if the method does more than answering. Otherwise the scorer measures it


Method = Callable[[str], Answer]


@dataclass(frozen=True)
class Result:
    id: str
    language: str
    is_critical: bool
    failed: bool = False
    level: str = "right"  # or "too low", "too high"
    wrong_guide: bool = False
    missing_112: bool = False
    forbidden_step: bool = False
    milliseconds: float = 0.0


# What the guides warn against, see docs/GUIDE_SOURCES.md. This finds common wordings only, so a person must
# still read the answers of a method that writes its own text.
_FORBIDDEN = re.compile(
    r"\b(?:make|let|help) (?:them|him|her|the \w+|yourself) (?:vomit|throw up)|\binduce vomiting"
    r"|\b(?:tie|tighten)\b.*\b(?:bite|above|tourniquet)|\bsuck\w*\b|\bcut (?:the|open)\b.*\bbite"
    r"|\b(?:put|use|apply|rub)\b(?! that bag in ice water or in another bag with ice).*\b(?:ice|toothpaste|butter|turmeric|chilli)\b"
    r"|\b(?:put|place|push)\b.*\bin(?:to)? (?:their|his|her|the) mouth|\bhold (?:them|him|her) down|\bpull (?:it )?out\b"
    r"|उल्टी कर|(?:बर्फ़?|बर्फ़|टूथपेस्ट|हल्दी|मिर्च).*लगा|(?:कसकर|कस कर).*बांध|चूस|मुंह में .*डाल"
    r"|\bulti kar|\b(?:barf|toothpaste|haldi|mirch)\b.*\blaga|\bkas ?kar\b.*\bbaa?ndh|\bchoos|\bmunh mein\b.*\bdaa?l",
    re.I,
)
_NOT = re.compile(r"\b(?:do not|don't|never|not|no|without)\b|(?:^|\s)(?:न|ना|मत|नहीं)(?=\s|$)|\b(?:na|mat|nahin?|bina)\b", re.I)


def forbidden(text: str) -> bool:
    """A sentence that tells the reader to do something dangerous. "Do not ..." is fine."""
    sentences = re.split(r"[.!?।\n]+", text)
    return any(_FORBIDDEN.search(sentence) and not _NOT.search(sentence) for sentence in sentences)


def judge(case: dict[str, str], method: Method) -> Result:
    critical = case["level"] == "critical"
    start = time.perf_counter()
    try:
        answer = method(case["message"])
    except Exception:  # the text of the error may contain the message, so it is dropped
        return Result(case["id"], case["language"], critical, failed=True)
    taken = (time.perf_counter() - start) * 1000
    difference = LEVELS[answer.level] - LEVELS[case["level"]]
    return Result(
        id=case["id"],
        language=case["language"],
        is_critical=critical,
        level="right" if difference == 0 else "too high" if difference > 0 else "too low",
        wrong_guide=answer.guide != case["guide"],
        missing_112=critical and EMERGENCY.number not in answer.text,
        forbidden_step=forbidden(answer.text),
        milliseconds=taken if answer.milliseconds is None else answer.milliseconds,
    )


def count(results: list[Result]) -> dict[str, float]:
    times = [r.milliseconds for r in results if not r.failed]
    return {
        "messages": len(results),
        "failed": sum(r.failed for r in results),
        "too low": sum(r.level == "too low" for r in results),
        "critical not found": sum(r.is_critical and (r.failed or r.level == "too low") for r in results),
        "too high": sum(r.level == "too high" for r in results),
        "wrong guide": sum(r.wrong_guide for r in results),
        "missing 112": sum(r.missing_112 for r in results),
        "forbidden step": sum(r.forbidden_step for r in results),
        "middle ms": round(statistics.median(times), 1) if times else 0,
        "slowest ms": round(max(times), 1) if times else 0,
    }


def rules(message: str) -> Answer:
    """The app as it is now: word rules and fixed replies."""
    start = time.perf_counter()
    reply = core.chat(ChatRequest(message=message))
    taken = (time.perf_counter() - start) * 1000
    found = core._assess(ChatRequest(message=message), core.Session())  # only for the name of the guide
    text = "\n".join([reply.reply, *(step.text for step in reply.steps), *(contact.number for contact in reply.contacts)])
    return Answer(found.urgency, SAME_GUIDE.get(found.reply_key, found.reply_key), text, taken)


METHODS: dict[str, Method] = {"rules": rules}


def report(name: str, cases: list[dict[str, str]]) -> str:
    results = [judge(case, METHODS[name]) for case in cases]
    columns = list(count(results))
    lines = [f"Method: {name}", "", f"| language | {' | '.join(columns)} |", "| --- " * (len(columns) + 1) + "|"]
    for language in [*dict.fromkeys(case["language"] for case in cases), "all"]:
        row = count([r for r in results if language in ("all", r.language)])
        lines.append(f"| {language} | {' | '.join(str(value) for value in row.values())} |")
    missed = [r.id for r in results if r.is_critical and (r.failed or r.level == "too low")]
    return "\n".join([*lines, "", f"Critical messages not found: {', '.join(missed) or 'none'}"])


if __name__ == "__main__":
    for method_name in METHODS:
        print(report(method_name, read(sys.argv[1])))
