"""What every reader must offer, and a fake one for tests."""

from collections.abc import Callable
from typing import Protocol


class ReadError(Exception):
    """A reader could not answer. It has only a short code, never the text of a message or of an error."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class Reader(Protocol):
    name: str  # for the log: the version of the prompt and the model

    def read(self, message: str) -> str:
        """The answer of the AI as it comes. app/ai/answer.py checks it."""
        ...


class FakeReader:
    """For tests and practice. It calls nothing outside. What it says is no result of an AI."""

    name = "prompt=none model=fake"

    def __init__(self, answer: str | Callable[[str], str]) -> None:
        self._answer = answer
        self.seen: list[str] = []

    def read(self, message: str) -> str:
        self.seen.append(message)
        return self._answer(message) if callable(self._answer) else self._answer
