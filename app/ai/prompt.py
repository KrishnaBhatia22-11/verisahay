"""Build the request from a prompt file. The message of the user is data between two random markers."""

import secrets
from pathlib import Path
from typing import NamedTuple

from app.privacy import visible

FOLDER = Path(__file__).parent / "prompts"
VERSION = "read_v1"


class Prompt(NamedTuple):
    rules: str  # goes into the system instruction. No text of a user is ever in it
    data: str


def load(version: str = VERSION) -> str:
    return (FOLDER / f"{version}.md").read_text(encoding="utf-8")


def build(message: str, text: str) -> Prompt:
    """A new marker for every message. Nobody can close it early, because nobody can know it."""
    message = visible(message)
    marker = f"DATA-{secrets.token_hex(16)}"
    return Prompt(text.replace("{marker}", marker), f"<{marker}>\n{message}\n</{marker}>")
