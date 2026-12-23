"""Score a set of made-up test messages with the current rules. It prints made-up messages only.

Run from the project folder: python -m scripts.score_messages tests/new_messages.json
"""

import json
import sys
from pathlib import Path

from app import core
from app.schemas import ChatRequest


def result_of(case: dict[str, str]) -> tuple[str, str]:
    """The result, and what the app answered."""
    request = ChatRequest(message=case["message"])
    found = core._assess(request, core.Session())
    key, critical, group = found.reply_key, found.urgency == "critical", case["group"]
    shown = f"{key}, {found.urgency}, {list(found.session.danger_signs)}"
    if group == "self_harm":
        if critical and key == "self_harm":
            return "right", shown
        return ("critical, wrong reply" if critical else "MISSED"), shown
    if group == "danger":
        return ("right" if critical else "MISSED"), shown
    if critical:
        return "FALSE ALARM", shown
    if group == "feeling":
        want = "emotional_support" if case["who"] == "self" else "emotional_support_other"
        return ("right" if key == want else "no or wrong support reply"), shown
    # Harmless: a support reply or an incident reply is wrong too, but it is not an alarm.
    return ("right" if key == "unknown" else "not critical, but wrong reply"), shown


def main(path: str) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    totals: dict[str, dict[str, int]] = {}
    lines = []
    for case in json.loads(Path(path).read_text(encoding="utf-8")):
        result, shown = result_of(case)
        group = totals.setdefault(case["group"], {})
        group[result] = group.get(result, 0) + 1
        if result != "right":
            lines.append(f"{result} | {case['id']} | {case['message']} | {shown}")
    for group, results in totals.items():
        print(f"{group}: {results}")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
