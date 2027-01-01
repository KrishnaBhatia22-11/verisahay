"""Used by every test file."""

import os
from collections.abc import Iterator

import pytest

# Before the app is loaded: no test may ever use a real key or ask a real AI, whatever is set on this computer.
for name in ("USE_AI", "GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_MODEL", "SERVE_PAGE", "MCP_KEY"):
    os.environ.pop(name, None)

from app import main  # noqa: E402
from tests.test_chat import client  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def one_open_client() -> Iterator[None]:
    """Keep the shared client open. A closed one opens a new local connection for every request, and with several
    test runs at the same time Windows has no free port left. Then all tests hang."""
    main.PURGE_SECONDS = 3600  # the cleanup must not run in the middle of a test
    with client:
        yield


@pytest.fixture(autouse=True)
def fresh_request_limit() -> None:
    """All tests come from the same address."""
    main.LIMITER.reset()
