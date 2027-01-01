"""Score made-up emergencies that other people wrote in the form of docs/FAIR_TEST.md. Once.

    python -m scripts.fair_test check FILE    list rows with a problem, by number and without the text
    python -m scripts.fair_test score FILE    score every row with the word rules and save the result next to the file. Works once

FILE is the CSV that Google Forms gives. Keep it in private/, which never gets into Git. Nothing is sent anywhere, and the result
holds numbers only, never a message. Nobody but the writer decides what is right: the answers of the form are compared as they are.
"""

import csv
import hashlib
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

from app import core
from app.privacy import mask
from app.schemas import ChatRequest
from app.text import clean
from scripts.human_messages import MAX_LENGTH, _known_messages

AGREE = "I am 18 or older, and everything that I write is made up"
MESSAGE = "What would the person type?"
LANGUAGE = "Language"
DANGER = "How bad is it?"
KIND = "What is it about?"
COLUMNS = (AGREE, MESSAGE, LANGUAGE, DANGER, KIND)
YES = "Yes"
LANGUAGES = {"English": "english", "Hindi": "hindi", "Hinglish": "hinglish"}
LEVELS = {
    "Somebody could die or be badly hurt right now": "critical",
    "Help is needed soon, but nobody is in danger right now": "urgent",
    "No emergency": "normal",
}
# What the reply must be about. None: the kind is not compared.
KINDS = {
    "Road accident": {"road_accident"},
    "Illness or injury": {"medical_emergency"},
    "Attack or threat": {"violence"},
    "Not safe at home": {"domestic_violence"},
    "Online fraud": {"cyber_fraud"},
    "Thoughts of hurting oneself": {"self_harm"},
    "Something else": None,
}
ORDER = ("normal", "urgent", "critical")


def read(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    """The rows with their number in the file, and what is wrong with the file. Times and other columns are dropped at once."""
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file))
    except (OSError, UnicodeDecodeError, csv.Error):
        return [], ["The file cannot be read as a CSV file in UTF-8."]
    if not rows:
        return [], ["There are no answers in the file."]
    if missing := [name for name in COLUMNS if name not in rows[0]]:
        return [], [f"These questions are missing, or have another text than in docs/FAIR_TEST.md: {', '.join(missing)}"]
    return [{"row": str(number), **{name: (row[name] or "").strip() for name in COLUMNS}} for number, row in enumerate(rows, start=2)], []


def _problem(row: dict[str, str], seen: dict[str, str], known: set[str]) -> str | None:
    message, same = row[MESSAGE], clean(row[MESSAGE])
    hidden = mask(message) != message
    checks = (
        (row[AGREE] != YES, "did not say that it is made up and that they are 18. Delete this row"),
        (row[LANGUAGE] not in LANGUAGES or row[DANGER] not in LEVELS or row[KIND] not in KINDS, "has an answer that is not in the form"),
        (not message, "has no message"),
        (len(message) > MAX_LENGTH, f"is longer than {MAX_LENGTH} characters"),
        (hidden, "looks like personal data. Delete this row"),
        (same in seen, f"is the same as row {seen.get(same)}"),
        (same in known, "is already in this project, so it is not new"),
    )
    return next((text for wrong, text in checks if wrong), None)


def check(path: Path) -> list[str]:
    rows, problems = read(path)
    known, seen = _known_messages(path) if rows else set(), {}
    for row in rows:
        if problem := _problem(row, seen, known):
            problems.append(f"row {row['row']} {problem}")
        seen.setdefault(clean(row[MESSAGE]), row["row"])
    return problems


def _answer(row: dict[str, str]) -> tuple[str, bool | None]:
    """The urgency that the page would show, and if the reply was about the right thing."""
    triage = core.triage(ChatRequest(message=row[MESSAGE]))
    chat = core.chat(ChatRequest(message=row[MESSAGE]))
    urgency = max(triage.urgency, chat.urgency, key=ORDER.index)
    if (wanted := KINDS[row[KIND]]) is None:
        return urgency, None
    # The number 14416 alone is no proof: the reply "I am not sure what happened" shows it too.
    found = {chat.incident_type} | ({"self_harm"} if {"self-harm", "overdose"} & set(triage.danger_signs) else set())
    return urgency, bool(wanted & found)


def _of(part: int, whole: int) -> str:
    return f"{part} of {whole}"


def result(rows: list[dict[str, str]]) -> dict:
    found = [(row, LEVELS[row[DANGER]], *_answer(row)) for row in rows]
    dangers = [item for item in found if item[1] == "critical"]
    harmless = [item for item in found if item[1] == "normal"]
    kinds = [item for item in found if item[3] is not None]
    return {
        "messages": len(found),
        "dangers_found": _of(sum(shown == "critical" for _, _, shown, _ in dangers), len(dangers)),
        "dangers_found_by_language": {
            name: _of(sum(shown == "critical" for row, _, shown, _ in dangers if row[LANGUAGE] == name), sum(row[LANGUAGE] == name for row, *_ in dangers))
            for name in LANGUAGES
        },
        "harmless_called_critical": _of(sum(shown == "critical" for _, _, shown, _ in harmless), len(harmless)),
        "urgency_as_the_writer_said": _of(sum(shown == said for _, said, shown, _ in found), len(found)),
        "reply_about_the_right_thing": _of(sum(bool(right) for *_, right in kinds), len(kinds)),
        "rows_of_missed_dangers": [int(row["row"]) for row, _, shown, _ in dangers if shown != "critical"],
        "rows_with_another_reply": [int(row["row"]) for row, _, _, right in kinds if not right],
    }


def _version() -> str:
    """The commit of the rules, and if they were changed after it."""
    run = lambda *words: subprocess.run(["git", *words], cwd=Path(__file__).parent.parent, capture_output=True, text=True).stdout.strip()  # noqa: E731
    return f"{run('rev-parse', '--short', 'HEAD') or 'unknown'}{' with changes that are not committed' if run('status', '--porcelain', 'app') else ''}"


def score(path: Path) -> list[str]:
    saved = path.with_suffix(".fair_score.json")
    if saved.exists():
        return [f"These answers were already scored. The only fair score is in {saved.name}."]
    rows, _ = read(path)
    if problems := check(path):
        return [*problems, "Nothing was scored. Delete rows only for these reasons, and write down how many."]
    if others := sorted(other.name for other in path.parent.glob("*.fair_score.json")):
        return [f"There is already a fair score in this folder: {others[0]}. New answers from new people need a new folder, and both scores must be reported."]
    found = {"scored_on": str(date.today()), "rules": _version(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), **result(rows)}
    with saved.open("x", encoding="utf-8") as file:  # "x" never overwrites the first score
        file.write(json.dumps(found, indent=2) + "\n")
    print(json.dumps(found, indent=2))
    print(f"\nSaved in {saved}. This is the fair score. After any change of the rules, a new score of these answers is 'after tuning'.")
    return []


def _check_and_say(path: Path) -> list[str]:
    if not (problems := check(path)):
        print("No problem found. Now read every row yourself: a name or an address cannot be found by this check.")
    return problems


def main(arguments: list[str]) -> int:
    commands = {"check": _check_and_say, "score": score}
    if len(arguments) != 2 or arguments[0] not in commands:
        print(__doc__)
        return 2
    problems = commands[arguments[0]](Path(arguments[1]))
    print("\n".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
