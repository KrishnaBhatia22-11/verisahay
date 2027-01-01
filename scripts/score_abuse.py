"""Score the 40 messages about abuse in indirect words. It prints IDs and numbers, never a message.

Run from the project folder:
    python -m scripts.score_abuse           score the current rules. Only a look, nothing is saved
    python -m scripts.score_abuse --first   save the first score. Works once: the file is never overwritten

"Found" means that the person gets a reply for abuse: violence at home, an attack, somebody who sees it, or a hurt child.
"Exact" means that it is the reply that was expected. "Too low" means a lower urgency than expected.
The 8 harmless messages use the same words as abuse. A reply for abuse there is a false alarm.
"""

import json
import sys
from datetime import date
from pathlib import Path

from scripts.score_test_set import read, score

SET = Path(__file__).parent.parent / "tests" / "data" / "abuse_indirect_40.csv"
FIRST = SET.with_suffix(".first_score.json")
ABUSE = {"domestic_violence", "domestic_violence_witness", "violence", "child_abuse"}
CHILD = {"child_abuse"}


def result() -> dict:
    rows = [score(case) for case in read(SET)]
    abuse = [row for row in rows if row.case["guide"] in ABUSE]
    harmless = [row for row in rows if row.case["guide"] not in ABUSE]
    names = lambda found: [row.case["id"] for row in found]  # noqa: E731
    languages = dict.fromkeys(row.case["language"] for row in abuse)
    return {
        "abuse": len(abuse),
        "found": sum(row.shown in ABUSE for row in abuse),
        "found_by_language": {
            language: f"{sum(row.shown in ABUSE for row in abuse if row.case['language'] == language)} of {sum(row.case['language'] == language for row in abuse)}"
            for language in languages
        },
        "hurt_children": f"{sum(row.shown in CHILD for row in abuse if row.case['guide'] in CHILD)} of {sum(row.case['guide'] in CHILD for row in abuse)} got the reply for a hurt child",
        "exact": sum(row.guide == "right" for row in abuse),
        "missed": names(row for row in abuse if row.shown not in ABUSE),
        "another_abuse_reply": names(row for row in abuse if row.shown in ABUSE and row.guide != "right"),
        "too_low": names(row for row in abuse if row.level == "too low"),
        "harmless": len(harmless),
        "false_alarms": names(row for row in harmless if row.shown in ABUSE),
    }


def main(arguments: list[str]) -> int:
    if arguments not in ([], ["--first"]):
        print(__doc__)
        return 2
    if arguments and FIRST.exists():
        print("The first score is already saved. Every later score is a score after tuning.")
        return 1
    found = result()
    if arguments:
        with FIRST.open("x", encoding="utf-8") as file:  # "x" never overwrites
            file.write(json.dumps({"scored_on": str(date.today()), **found}, indent=2) + "\n")
    print("FIRST SCORE" if arguments else "Not the first score: after tuning" if FIRST.exists() else "Not saved")
    print(json.dumps(found, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
