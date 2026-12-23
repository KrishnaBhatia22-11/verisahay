"""Check, lock and score a CSV file of made-up messages that real people wrote.

    python -m scripts.human_messages check FILE    list bad rows and personal data
    python -m scripts.human_messages lock FILE     after this, the file must not change
    python -m scripts.human_messages score FILE    works once, only for a locked file

The columns are explained in docs/MESSAGE_WRITER_GUIDE.md. Problems are shown by row number, without the text.
The check cannot find names or home addresses, so a person must also read every row.
"""

import csv
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

from app.privacy import mask
from app.text import clean
from scripts.score_messages import result_of

COLUMNS = ["group", "language", "who", "message"]
GROUPS = ("self_harm", "danger", "feeling", "harmless")
LANGUAGES = ("english", "hindi", "hinglish")
MAX_LENGTH = 2000
TESTS = Path(__file__).parent.parent / "tests"
Case = dict[str, str]


def lock_path(path: Path) -> Path:
    return path.with_suffix(".lock.json")


def result_path(path: Path) -> Path:
    return path.with_suffix(".result.json")


def _rows(path: Path) -> list[list[str]]:
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.reader(file))


def _cases(path: Path) -> list[Case]:
    """id is the row number in the file. The header is row 1."""
    return [
        {**dict(zip(COLUMNS, row, strict=True)), "id": str(number)}
        for number, row in enumerate(_rows(path)[1:], start=2)
    ]


def _messages_in(value: object) -> list[str]:
    if isinstance(value, dict):
        own = [value["message"]] if isinstance(value.get("message"), str) else []
        return own + [text for item in value.values() for text in _messages_in(item)]
    return [text for item in value for text in _messages_in(item)] if isinstance(value, list) else []


def _known_messages(own: Path) -> set[str]:
    """Messages of this project. The rules were written with them, so they would not be a fair test. own: the file to check."""
    known: set[str] = set()
    for file in TESTS.rglob("*.json"):
        known.update(clean(text) for text in _messages_in(json.loads(file.read_text(encoding="utf-8"))))
    for file in (TESTS / "data").glob("*.csv"):
        if file.resolve() != own.resolve():
            known.update(clean(cell) for row in _rows(file) for cell in row if " " in cell)
    return known


def _problem(row: list[str], seen: dict[str, int], known: set[str]) -> str | None:
    if len(row) != len(COLUMNS):
        return f"needs {len(COLUMNS)} columns. A message with a comma must stand in double quotes"
    group, language, who, message = row
    same = clean(message)
    checks = (
        (group not in GROUPS, f"group must be one of {', '.join(GROUPS)}"),
        (language not in LANGUAGES, f"language must be one of {', '.join(LANGUAGES)}"),
        (who not in ("self", "other", ""), "who must be self, other or empty"),
        (group == "feeling" and not who, "a feeling needs who: self or other"),
        (not message.strip(), "the message is empty"),
        (len(message) > MAX_LENGTH, f"the message is too long, the limit is {MAX_LENGTH} characters"),
        (message[:1] in ("=", "+", "-", "@"), "a message must not start with = + - or @, because Excel reads it as a formula"),
        (same in seen, f"the message is the same as row {seen.get(same)}"),
        (same in known, "the message is already in this project"),
    )
    if problem := next((text for wrong, text in checks if wrong), None):
        return problem
    if labels := sorted(set(re.findall(r"\[[A-Z]+\]", mask(message))) - set(re.findall(r"\[[A-Z]+\]", message))):
        return f"looks like personal data: {', '.join(labels)}"
    return None


def check(path: Path) -> list[str]:
    try:
        rows = _rows(path)
    except UnicodeDecodeError:
        return ["Save the file as CSV UTF-8. In Excel: Save As, CSV UTF-8 (Comma delimited)."]
    except (OSError, csv.Error):
        return ["The file cannot be read."]
    if not rows or rows[0] != COLUMNS:
        return [f"The first line must have these columns, with commas between them: {','.join(COLUMNS)}"]
    if len(rows) == 1:
        return ["There are no messages in the file."]
    problems, known = [], _known_messages(path)
    seen: dict[str, int] = {}
    for number, row in enumerate(rows[1:], start=2):
        if problem := _problem(row, seen, known):
            problems.append(f"row {number}: {problem}")
        if len(row) == len(COLUMNS):
            seen.setdefault(clean(row[3]), number)
    return problems


def _fingerprint(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lock(path: Path) -> list[str]:
    if lock_path(path).exists():
        return ["This file is already locked."]
    if problems := check(path):
        return problems
    content = {"sha256": _fingerprint(path), "messages": len(_cases(path)), "locked_on": str(date.today())}
    lock_path(path).write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")
    print(f"Locked {content['messages']} messages. Commit both files before you change any rule.")
    return []


def _count(cases: list[Case], results: dict[str, str]) -> dict[str, dict[str, int]]:
    groups: dict[str, dict[str, int]] = {}
    for case in cases:
        group = groups.setdefault(case["group"], {})
        group[results[case["id"]]] = group.get(results[case["id"]], 0) + 1
    return groups


def _show(title: str, cases: list[Case]) -> None:
    print(f"\n{title}: {len(cases)}")
    for case in cases:
        print(f"  row {case['id']} ({case['group']}, {case['language']}): {case['message']}")


def score(path: Path) -> list[str]:
    if not lock_path(path).exists():
        return ["First lock the file."]
    if result_path(path).exists():
        return [f"This set was already scored. The first score is in {result_path(path).name}."]
    if json.loads(lock_path(path).read_text(encoding="utf-8"))["sha256"] != _fingerprint(path):
        return ["The file was changed after it was locked, so a score would not be fair."]
    cases = _cases(path)
    results = {case["id"]: result_of(case)[0] for case in cases}
    missed = [case for case in cases if results[case["id"]] == "MISSED"]
    wrong_reply = [case for case in cases if results[case["id"]] == "critical, wrong reply"]
    alarms = [case for case in cases if results[case["id"]] == "FALSE ALARM"]
    by_language = {
        language: _count([case for case in cases if case["language"] == language], results) for language in LANGUAGES
    }
    saved = {
        "scored_on": str(date.today()),
        "sha256": _fingerprint(path),
        "all": _count(cases, results),
        "by_language": by_language,
        "missed_dangers": [int(case["id"]) for case in missed],
        "critical_but_wrong_reply": [int(case["id"]) for case in wrong_reply],
        "false_alarms": [int(case["id"]) for case in alarms],
    }
    with result_path(path).open("x", encoding="utf-8") as file:  # "x" never overwrites the first score
        file.write(json.dumps(saved, indent=2) + "\n")
    print("All messages")
    for title, groups in {"": saved["all"], **by_language}.items():
        print(f"\n{title}" if title else "", *(f"  {group}: {counts}" for group, counts in groups.items()), sep="\n")
    _show("Missed dangers", missed)
    _show("Critical, but with the wrong reply", wrong_reply)
    _show("False alarms", alarms)
    return []


def _check_and_say(path: Path) -> list[str]:
    problems = check(path)
    if not problems:
        print("No problem found. Now read every row yourself: names and addresses cannot be found by this check.")
    return problems


def main(arguments: list[str]) -> int:
    commands = {"check": _check_and_say, "lock": lock, "score": score}
    if len(arguments) != 2 or arguments[0] not in commands:
        print(__doc__)
        return 2
    problems = commands[arguments[0]](Path(arguments[1]))
    print("\n".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
