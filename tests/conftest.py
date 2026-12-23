"""Every test starts with a fresh request limit, because all tests come from the same address."""

import pytest

from app.main import LIMITER


@pytest.fixture(autouse=True)
def fresh_request_limit():
    LIMITER.reset()
