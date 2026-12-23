"""Settings from environment variables. Must not import FastAPI.

A wrong value never stops the app: the safe value is used and the name of the setting is reported. The value
itself is never reported, because it could be a key that was pasted in the wrong place.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    require_review: bool = False  # show a guide only while its source check is complete and fresh
    session_db: str = ""  # path of the SQLite file. Empty: sessions stay in memory
    max_sessions: int = 10_000  # more than one client can create in the 60 minutes a session lives
    max_body_bytes: int = 32_768  # 2000 emoji written as \u codes need about 24,000
    max_state_length: int = 100
    requests_per_minute: int = 120  # for each client. One message is two requests: triage and chat


def load(env: Mapping[str, str]) -> tuple[Settings, list[str]]:
    """The settings, and the names of those with a wrong value."""
    wrong: list[str] = []

    def switch(name: str) -> bool:
        value = env.get(name, "").strip()
        if value not in ("", "0", "1"):
            wrong.append(name)
        return value not in ("", "0")  # unclear means on, which is the strict choice

    normal = Settings()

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
        max_sessions=number("MAX_SESSIONS", normal.max_sessions, 10, 1_000_000),
        max_body_bytes=number("MAX_BODY_BYTES", normal.max_body_bytes, 1_000, 10_000_000),
        max_state_length=number("MAX_STATE_LENGTH", normal.max_state_length, 10, 1_000),
        requests_per_minute=number("REQUESTS_PER_MINUTE", normal.requests_per_minute, 1, 100_000),
    )
    return found, wrong


CURRENT, WRONG = load(os.environ)
