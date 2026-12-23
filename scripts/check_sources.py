"""List every contact and guide that is too old or has no reviewer. Ends with code 1 if something is old.

Run from the project folder: python -m scripts.check_sources
"""

import sys
from datetime import date

from app.sources import MAX_AGE_DAYS, Source, all_sources


def _problems(item: Source, today: date) -> list[str]:
    found = []
    if item.checked is None:
        found.append("never checked")
    elif item.is_old(today):
        found.append(f"last checked {item.checked}, the limit is {MAX_AGE_DAYS[item.kind]} days")
    if not item.source:
        found.append("no source")
    if not item.approved_by.strip():
        found.append("no reviewer")
    return found


def report(today: date) -> list[str]:
    return [
        f"{item.kind}: {item.name}: {', '.join(found)}"
        for item in all_sources()
        if (found := _problems(item, today))
    ]


def main() -> int:
    today = date.today()
    lines = report(today)
    print("\n".join(lines) or "Everything is reviewed and up to date.")
    old = [item.name for item in all_sources() if item.is_old(today)]
    print(f"\n{len(lines)} of {len(all_sources())} need attention, {len(old)} of them are old or were never checked.")
    return 1 if old else 0


if __name__ == "__main__":
    sys.exit(main())
