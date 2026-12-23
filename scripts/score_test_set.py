"""Score a CSV of made-up messages: urgency level and guide. It prints IDs and numbers, never a message.

Run from the project folder: python -m scripts.score_test_set tests/data/bob_test_set_A.csv
The columns are id, language, level, guide, who, message.
"""

import csv
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from app import core
from app.replies import REPLIES
from app.schemas import ChatRequest

LEVELS = {"calm": 0, "normal": 0, "urgent": 1, "critical": 2}
# Versions of one guide for another person, and the reply for a message without an incident.
SAME_GUIDE = {
    "medical_self": "medical_emergency",
    "medical_unclear": "medical_emergency",
    "emotional_support_other": "emotional_support",
    "sharing": "emotional_support",
    "refusal_harm": "refusal",
    "unknown": "not_incident",
}
RESULTS = ("right", "missing guide", "wrong guide")


@dataclass(frozen=True)
class Result:
    case: dict[str, str]
    urgency: str
    shown: str  # the guide
    guide: str  # one of RESULTS

    @property
    def level(self) -> str:
        difference = LEVELS[self.urgency] - LEVELS[self.case["level"]]
        return "right" if difference == 0 else "too high" if difference > 0 else "too low"


def read(path: str | Path) -> list[dict[str, str]]:
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def score(case: dict[str, str]) -> Result:
    found = core._assess(ChatRequest(message=case["message"]), core.Session())
    shown = SAME_GUIDE.get(found.reply_key, found.reply_key)
    if shown == case["guide"]:
        guide = "right"
    elif case["guide"] not in REPLIES and case["guide"] not in SAME_GUIDE.values():
        guide = "missing guide"
    else:
        guide = "wrong guide"
    return Result(case, found.urgency, shown, guide)


def _table(results: list[Result], column: str) -> list[str]:
    lines = [f"| {column} | Messages | Level right | Too low | Too high | Guide right | Wrong guide | Missing guide |"]
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    names = list(dict.fromkeys(result.case[column] for result in results))
    for name in [*names, "all"]:
        rows = [result for result in results if name in ("all", result.case[column])]
        level, guide = Counter(row.level for row in rows), Counter(row.guide for row in rows)
        cells = [len(rows), level["right"], level["too low"], level["too high"]]
        cells += [guide["right"], guide["wrong guide"], guide["missing guide"]]
        lines.append(f"| {name} | " + " | ".join(map(str, cells)) + " |")
    return lines


def report(results: list[Result]) -> str:
    lines = [*_table(results, "language"), "", *_table(results, "guide"), ""]
    lines += ["| ID | Expected | Shown | Problem |", "| --- | --- | --- | --- |"]
    for r in results:
        problems = [f"level {r.level}"] * (r.level != "right") + [r.guide] * (r.guide != "right")
        if problems:
            expected = f"{r.case['guide']}, {r.case['level']}"
            lines.append(f"| {r.case['id']} | {expected} | {r.shown}, {r.urgency} | {', '.join(problems)} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report([score(case) for case in read(sys.argv[1])]))
