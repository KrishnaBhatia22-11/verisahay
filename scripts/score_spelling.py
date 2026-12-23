"""Is a danger still found when Hinglish is spelled in another way? It prints IDs and numbers, never a message.

Run from the project folder: python -m scripts.score_spelling tests/data/spelling.csv
The columns are id, original, one, two, three. Every message is a danger.
"""

import sys

from app import rules
from scripts.score_test_set import read

SPELLINGS = ("original", "one", "two", "three")


def missed(path: str) -> dict[str, list[str]]:
    """The IDs whose danger was not found, for every column."""
    rows = read(path)
    return {name: [row["id"] for row in rows if not rules.danger_signs(row[name])] for name in SPELLINGS}


def report(path: str) -> str:
    total = len(read(path))
    lines = ["| Spelling | Messages | Danger found | Missed |", "| --- | --- | --- | --- |"]
    for name, ids in missed(path).items():
        lines.append(f"| {name} | {total} | {total - len(ids)} | {', '.join(ids) or 'none'} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(sys.argv[1]))
