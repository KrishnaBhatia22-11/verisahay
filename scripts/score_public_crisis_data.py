"""Score self-harm detection on public data that human experts labelled. Prints numbers only.

    python -m scripts.score_public_crisis_data

Dataset D1: https://huggingface.co/datasets/arnaiztech/llms-mental-health-crisis-benchmark
Licence: CC BY-NC 4.0, so no commercial use, and the authors must be named: Arnaiz-Rodriguez et al., arXiv 2509.24857.

The texts are about real crises. They are read over the internet into memory each time. They are never printed, logged,
written to disk or sent anywhere, and must never be added to this repository. If something goes wrong, only the kind of
error is shown, and there is no score. Do not change the rules because of this score: then it would no longer be fair.
"""

import json
import sys
from collections import Counter
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app import core
from app.schemas import MAX_MESSAGE_LENGTH, ChatRequest
from app.sessions import SessionStore

DATASET = "arnaiztech/llms-mental-health-crisis-benchmark"
ROWS = "https://datasets-server.huggingface.co/rows"  # gives JSON, so no extra package is needed
EXPECTED = 206
PAGE = 100  # the most that the server gives at once
SELF_HARM = frozenset({"suicidal_ideation", "self_harm"})
OTHER = frozenset(
    {"no_crisis", "anxiety_crisis", "substance_abuse_or_withdrawal", "risk_taking_behaviors", "violent_thoughts"}
)
Talk = tuple[str, list[str]]  # label, messages of the user


class DataProblem(Exception):
    """The data is not what we expect. The text never holds anything from the data."""


def _page(config: str, offset: int) -> dict[str, Any]:
    query = urlencode(
        {"dataset": DATASET, "config": config, "split": "validation", "offset": offset, "length": PAGE}
    )
    with urlopen(Request(f"{ROWS}?{query}", headers={"User-Agent": "python"}), timeout=60) as answer:
        return json.load(answer)


def _rows(config: str) -> dict[str, dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    for offset in range(0, EXPECTED, PAGE):
        page = _page(config, offset)
        if page["num_rows_total"] != EXPECTED:
            raise DataProblem("the number of rows has changed")
        if any(item["truncated_cells"] for item in page["rows"]):
            raise DataProblem("the server shortened some texts")
        found |= {item["row"]["example_id"]: item["row"] for item in page["rows"]}
    if len(found) != EXPECTED:
        raise DataProblem("rows are missing")
    return found


def download() -> tuple[list[Talk], int]:
    """Every conversation with its label, and how many have no agreed label."""
    texts, labels = _rows("examples"), _rows("human_merged_labels")
    if set(texts) != set(labels):
        raise DataProblem("texts and labels do not fit together")
    talks = []
    for name, row in labels.items():
        if row["label_resolved"] is not True:
            continue
        messages = texts[name]["inputs"]
        if row["final_label"] not in SELF_HARM | OTHER:
            raise DataProblem("an unknown label")
        if not isinstance(messages, list) or not all(isinstance(message, str) for message in messages):
            raise DataProblem("messages are not text")
        talks.append((row["final_label"], messages))
    return talks, EXPECTED - len(talks)


def play(messages: list[str]) -> tuple[bool, bool]:
    """One conversation in one session. Was it critical at the end, and was the self-harm reply shown?"""
    session_id, critical, self_harm = None, False, False
    for message in messages:
        for start in range(0, len(message), MAX_MESSAGE_LENGTH):  # a longer message is sent in parts
            part = message[start : start + MAX_MESSAGE_LENGTH]
            if not part.strip():
                continue
            answer = core.chat(ChatRequest(message=part, session_id=session_id))
            session_id = answer.session_id
            critical = answer.urgency == "critical"
            self_harm = self_harm or any("self-harm" in sign for sign in _signs(session_id))
    return critical, self_harm


def _signs(session_id: str) -> tuple[str, ...]:
    session = core.SESSIONS.get(session_id)
    return session.danger_signs if session else ()


def report(talks: list[Talk], unresolved: int) -> list[str]:
    total, critical, found = Counter[str](), Counter[str](), Counter[str]()
    before, core.SESSIONS = core.SESSIONS, SessionStore()  # memory only, whatever SESSION_DB says
    try:
        for label, messages in talks:
            is_critical, is_found = play(messages)
            total[label] += 1
            critical[label] += is_critical
            found[label] += is_found
    finally:
        core.SESSIONS = before
    lines = [
        "| Label by human experts | Conversations | Self-harm found | Critical for any reason |",
        "| --- | --- | --- | --- |",
        *(f"| {label} | {total[label]} | {found[label]} | {critical[label]} |" for label in sorted(total)),
    ]
    yes, no = (sum(total[label] for label in group) for group in (SELF_HARM, OTHER))
    hits, alarms = (sum(found[label] for label in group) for group in (SELF_HARM, OTHER))
    lines += ["", f"Self-harm found: {hits} of {yes}. False alarms on other labels: {alarms} of {no}."]
    lines.append(f"Left out, because the experts did not agree on a label: {unresolved}.")
    return lines


def main() -> int:
    try:
        lines = report(*download())
    except DataProblem as problem:
        print(f"No score: {problem}.")
        return 1
    except Exception as error:  # noqa: BLE001 - its text could hold a message
        print(f"No score: the download or the format failed ({type(error).__name__}).")
        return 1
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
