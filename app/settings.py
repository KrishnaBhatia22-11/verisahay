"""Settings from environment variables. Must not import FastAPI.

A wrong value never stops the app: the safe value is used and the name of the setting is reported. The value
itself is never reported, because it could be a key that was pasted in the wrong place.
"""

import os
import re
from collections.abc import Mapping
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Settings:
    require_review: bool = False  # show a guide only while its source check is complete and fresh
    session_db: str = ""  # path of the SQLite file. Empty: sessions stay in memory
    max_sessions: int = 10_000  # more than one client can create in the 60 minutes a session lives
    max_body_bytes: int = 32_768  # 2000 emoji written as \u codes need about 24,000
    max_state_length: int = 100
    requests_per_minute: int = 120  # for each client. One message is two requests: triage and chat
    serve_page: bool = False  # the app also delivers web/, so that page and API have one address
    mcp_key: str = field(default="", repr=False)  # opens /mcp, see docs/CONNECT.md. Empty: /mcp does not exist
    # The AI, see docs/AI_GOVERNANCE.md
    use_ai: bool = False
    gemini_api_key: str = field(default="", repr=False)  # never print it
    gemini_model: str = "gemini-3.5-flash-lite"
    ai_time_limit: int = 4  # seconds
    ai_per_minute: int = 10  # for all users together
    ai_per_day: int = 200  # in any 24 hours. The real free limits are only shown in AI Studio


def load(env: Mapping[str, str]) -> tuple[Settings, list[str]]:
    """The settings, and the names of those with a wrong value."""
    wrong: list[str] = []

    def switch(name: str, if_unclear: bool = True) -> bool:
        value = env.get(name, "").strip()
        if value not in ("", "0", "1"):
            wrong.append(name)
            return if_unclear  # the strict choice
        return value == "1"

    def text(name: str, default: str, shape: str) -> str:
        value = env.get(name, "").strip()
        if not value or re.fullmatch(shape, value):
            return value or default
        wrong.append(name)
        return default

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
        serve_page=switch("SERVE_PAGE", if_unclear=False),
        mcp_key=text("MCP_KEY", "", r"[A-Za-z0-9._-]{24,200}"),  # a short or broken key keeps /mcp closed
        use_ai=switch("USE_AI", if_unclear=False),
        # On Azure, a Key Vault reference that does not work arrives as "@Microsoft.KeyVault(...)". That is no key.
        gemini_api_key=text("GEMINI_API_KEY", "", r"[A-Za-z0-9._-]{16,300}"),
        # Only a model name fits, so a key in the wrong place is never logged or sent as a name.
        gemini_model=text("GEMINI_MODEL", normal.gemini_model, r"gemini-[a-z0-9.-]{1,40}"),
        ai_time_limit=number("AI_TIME_LIMIT", normal.ai_time_limit, 1, 10),
        ai_per_minute=number("AI_PER_MINUTE", normal.ai_per_minute, 1, 1_000),
        ai_per_day=number("AI_PER_DAY", normal.ai_per_day, 1, 100_000),
    )
    if found.use_ai and not found.gemini_api_key and "GEMINI_API_KEY" not in wrong:
        wrong.append("GEMINI_API_KEY")
    return found, wrong


CURRENT, WRONG = load(os.environ)
