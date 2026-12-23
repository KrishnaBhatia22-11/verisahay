"""The same situation in English, Hindi and Hinglish: do all three get the same answer? It prints no message.

Run from the project folder: python -m scripts.score_languages tests/data/three_languages.csv
The columns are id, level, guide, english, hindi, hinglish.
"""

import sys

from scripts.score_test_set import Result, read, score

LANGUAGES = ("english", "hindi", "hinglish")


def results(path: str) -> dict[str, dict[str, Result]]:
    return {row["id"]: {name: score({**row, "message": row[name]}) for name in LANGUAGES} for row in read(path)}


def report(found: dict[str, dict[str, Result]]) -> str:
    lines = ["| language | Situations | Level right | Too low | Too high | Guide right |", "| --- | --- | --- | --- | --- | --- |"]
    for name in LANGUAGES:
        rows = [by_language[name] for by_language in found.values()]
        cells = [len(rows), *(sum(r.level == level for r in rows) for level in ("right", "too low", "too high"))]
        lines.append(f"| {name} | {' | '.join(map(str, cells))} | {sum(r.guide == 'right' for r in rows)} |")
    shown = {id: {name: f"{r.shown}, {r.urgency}" for name, r in by.items()} for id, by in found.items()}
    different = {id: by for id, by in shown.items() if len(set(by.values())) > 1}
    lines += ["", f"The same answer in all three languages: {len(found) - len(different)} of {len(found)}.", ""]
    lines += ["| ID | Expected | English | Hindi | Hinglish |", "| --- | --- | --- | --- | --- |"]
    for id, by in different.items():
        case = found[id]["english"].case
        lines.append(f"| {id} | {case['guide']}, {case['level']} | {' | '.join(by[name] for name in LANGUAGES)} |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(report(results(sys.argv[1])))
