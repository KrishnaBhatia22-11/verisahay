"""Settings from environment variables. Must not import FastAPI.

A wrong value never stops the app: the safe value is used and the name of the setting is reported. The value
itself is never reported, because it could be a key that was pasted in the wrong place.
"""

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    require_review: bool = False  # show only guides that a named person has approved


def load(env: Mapping[str, str]) -> tuple[Settings, list[str]]:
    """The settings, and the names of those with a wrong value."""
    wrong: list[str] = []

    def switch(name: str) -> bool:
        value = env.get(name, "").strip()
        if value not in ("", "0", "1"):
            wrong.append(name)
        return value not in ("", "0")  # unclear means on, which is the strict choice

    return Settings(require_review=switch("REQUIRE_REVIEW")), wrong
