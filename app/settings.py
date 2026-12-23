"""Settings from environment variables. Must not import FastAPI.

A wrong value never stops the app: the safe value is used and the name of the setting is reported. The value
itself is never reported, because it could be a key that was pasted in the wrong place.
"""

from collections.abc import Mapping
from dataclasses import dataclass

from app.sessions import MAX_SESSIONS

@dataclass(frozen=True)
class Settings:
    require_review: bool = False  # show only guides that a named person has approved
    session_db: str = ""  # path of the SQLite file. Empty: sessions stay in memory
    max_sessions: int = MAX_SESSIONS


def load(env: Mapping[str, str]) -> tuple[Settings, list[str]]:
    """The settings, and the names of those with a wrong value."""
    wrong: list[str] = []

    def switch(name: str) -> bool:
        value = env.get(name, "").strip()
        if value not in ("", "0", "1"):
            wrong.append(name)
        return value not in ("", "0")  # unclear means on, which is the strict choice

    def number(name: str, default: int, least: int, most: int) -> int:
        value = env.get(name, "").strip()
        if not value:
            return default
        if value.isascii() and value.isdigit() and len(value) < 12 and least <= int(value) <= most:
            return int(value)
        wrong.append(name)
        return default

    found = Settings(
        require_review=switch("REQUIRE_REVIEW"),
        session_db=env.get("SESSION_DB", "").strip(),
        max_sessions=number("MAX_SESSIONS", MAX_SESSIONS, 10, 1_000_000),
    )
    return found, wrong
