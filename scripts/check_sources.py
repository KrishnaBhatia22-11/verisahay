"""List every contact, guide and line about rights that is too old or incomplete, and our own cautions.

Ends with code 1 if something needs attention. Run from the project folder: python -m scripts.check_sources
"""

import sys
from datetime import date

from app.replies import REPLIES
from app.sources import MAX_AGE_DAYS, OWN_CAUTION, STEP_SOURCES, Source, all_sources


def _problems(item: Source, today: date) -> list[str]:
    found = []
    if item.checked is None:
        found.append("never checked")
    elif item.is_old(today):
        found.append(f"last checked {item.checked}, the limit is {MAX_AGE_DAYS[item.kind]} days")
    if not item.links:
        found.append("no source")
    if item.incomplete:
        found.append("a step has no source and is not marked")
    return found


def report(today: date) -> list[str]:
    return [
        f"{item.kind}: {item.name}: {', '.join(found)}"
        for item in all_sources()
        if (found := _problems(item, today))
    ]


def own_cautions() -> list[tuple[str, int, str, bool]]:
    """Guide, step number, English text, and whether the whole step is our own."""
    return [
        (guide, number, REPLIES[guide]["english"].steps[number - 1], names == (OWN_CAUTION,))
        for guide, steps in STEP_SOURCES.items()
        for number, names in enumerate(steps, start=1)
        if OWN_CAUTION in names
    ]


def main() -> int:
    lines = report(date.today())
    print("\n".join(lines) or "Every step has a source or is marked, and no check is too old.")
    print(f"\n{len(lines)} of {len(all_sources())} need attention. No doctor or lawyer has reviewed anything.")
    print("\nOur own cautions, without a source:")
    for guide, number, text, whole in own_cautions():
        print(f"- {guide}, step {number}{'' if whole else ' (partly)'}: {text}")
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
