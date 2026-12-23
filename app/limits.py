"""Limits on the size of a body and on requests per minute. HTTP code, like app/main.py.

A limited user still sees the emergency number: it is in the error message, and GET /v1/contacts has no limit.
Addresses are kept in memory only and are never logged.
"""

import ipaddress
import math
import time
from collections import OrderedDict
from collections.abc import Callable
from threading import Lock

from starlette.datastructures import Headers
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app import core
from app.middleware import error_reply

MAX_CLIENTS = 10_000


class RateLimiter:
    """Every client has a bucket of requests that fills up again evenly over a minute."""

    def __init__(self, clock: Callable[[], float] = time.monotonic, max_clients: int = MAX_CLIENTS) -> None:
        self._clock = clock
        self._max_clients = max_clients
        self._lock = Lock()
        self._buckets: OrderedDict[str, tuple[float, float]] = OrderedDict()  # requests left, time

    def __len__(self) -> int:
        return len(self._buckets)

    def reset(self) -> None:
        with self._lock:
            self._buckets.clear()

    @staticmethod
    def client_of(address: str) -> str:
        """One IPv6 user has a whole /64 network, so the network counts as one client."""
        try:
            ip = ipaddress.ip_address(address)
        except ValueError:
            return address
        return str(ipaddress.ip_network((ip, 64), strict=False)) if ip.version == 6 else address

    def wait_seconds(self, client: str, per_minute: int) -> int:
        """0 if the request is allowed. Otherwise the seconds until the next one is."""
        now = self._clock()
        with self._lock:
            left, before = self._buckets.pop(client, (float(per_minute), now))
            left = min(per_minute, left + max(0.0, now - before) * per_minute / 60)
            allowed = left >= 1
            self._buckets[client] = (left - 1 if allowed else left, now)
            while len(self._buckets) > self._max_clients:
                self._buckets.popitem(last=False)
        return 0 if allowed else max(1, math.ceil((1 - left) * 60 / per_minute))


class Limits:
    """Refuse too many requests and too large bodies before any other work is done."""

    def __init__(self, app: ASGIApp, limiter: RateLimiter) -> None:
        self.app = app
        self._limiter = limiter

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        # Reading contacts and health is always allowed.
        if scope["type"] != "http" or scope["method"] in ("GET", "HEAD"):
            await self.app(scope, receive, send)
            return
        address = scope["client"][0] if scope.get("client") else "unknown"
        # DELETE counts on its own, so that a limited user can still clear a session.
        kind = "delete" if scope["method"] == "DELETE" else "other"
        client = f"{kind} {self._limiter.client_of(address)}"
        if wait := self._limiter.wait_seconds(client, core.SETTINGS.requests_per_minute):
            await error_reply(scope, 429, {"Retry-After": str(wait)})(scope, receive, send)
            return
        body = await _read_body(scope, receive, core.SETTINGS.max_body_bytes)
        if body is None:
            await error_reply(scope, 413)(scope, receive, send)
            return
        await self.app(scope, _replay(body, receive), send)


async def _read_body(scope: Scope, receive: Receive, most: int) -> Message | None:
    """The whole body as one message, or None if it is too large."""
    length = Headers(scope=scope).get("content-length", "")
    if length.isascii() and length.isdigit() and (len(length) > 12 or int(length) > most):
        return None
    body = bytearray()
    while True:
        message = await receive()
        if message["type"] != "http.request":
            return message  # the client has left
        body += message.get("body", b"")
        if len(body) > most:
            return None
        if not message.get("more_body"):
            return {"type": "http.request", "body": bytes(body), "more_body": False}


def _replay(first: Message, receive: Receive) -> Receive:
    waiting = [first]

    async def next_message() -> Message:
        return waiting.pop() if waiting else await receive()

    return next_message
