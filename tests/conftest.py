"""Used by every test file."""

from collections.abc import Iterator

import pytest

from app import main
from tests.test_chat import client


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
