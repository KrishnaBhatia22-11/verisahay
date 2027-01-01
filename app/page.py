"""Deliver the page in web/ from the same address as the API, if SERVE_PAGE is on. HTTP code, like app/main.py.

Every file is read once at the start, and only these files can be asked for. So no path that a client writes ever
reaches the disk.
"""

import gzip
import re
from pathlib import Path

from fastapi import FastAPI
from starlette.requests import Request
from starlette.responses import Response

WEB = Path(__file__).resolve().parent.parent / "web"
# Fixed here, because Windows can have other types in its registry, and with "nosniff" the script would not run.
TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".webmanifest": "application/manifest+json",
    ".woff2": "font/woff2",
}
POLICY = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; "
    "manifest-src 'self'; worker-src 'self'; "
    "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
)
HEADERS = {
    "Content-Security-Policy": POLICY,
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), geolocation=(self), microphone=()",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Strict-Transport-Security": "max-age=31536000",  # browsers ignore it without HTTPS, so localhost still works
    "Cache-Control": "no-cache",  # after an update nobody keeps an old page with an old number
}


def same_address(html: str) -> str:
    """The page with the API at its own address, in the setting and in the policy."""
    api = re.search(r'<meta name="api" content="([^"]+)">', html)
    if not api or f"connect-src {api[1]};" not in html:
        raise ValueError("web/index.html has no API address, or its policy names another one")
    return html.replace(f"connect-src {api[1]};", "connect-src 'self';").replace(api[0], '<meta name="api" content="">')


def files() -> dict[str, tuple[bytes, str]]:
    found = {}
    for file in WEB.rglob("*"):
        if file.is_file() and file.suffix in TYPES:
            found[f"/{file.relative_to(WEB).as_posix()}"] = (file.read_bytes(), TYPES[file.suffix])
    html = same_address(found["/index.html"][0].decode("utf-8")).encode("utf-8")
    found["/index.html"] = found["/"] = (html, TYPES[".html"])
    return found


def _smaller(content: bytes, kind: str) -> bytes | None:
    """Text gets about four times smaller, which counts on a slow phone. Pictures and fonts are packed already."""
    if kind in (TYPES[".png"], TYPES[".woff2"]):
        return None
    packed = gzip.compress(content, mtime=0)
    return packed if len(packed) < len(content) else None


def add_page(app: FastAPI) -> None:
    for path, (content, kind) in files().items():

        async def send(request: Request, content: bytes = content, packed: bytes | None = _smaller(content, kind), kind: str = kind) -> Response:
            headers = {**HEADERS, "Content-Type": kind, "Vary": "Accept-Encoding"}
            if packed and "gzip" in request.headers.get("accept-encoding", ""):
                return Response(packed, headers={**headers, "Content-Encoding": "gzip"})
            return Response(content, headers=headers)

        app.add_route(path, send, methods=["GET"], include_in_schema=False)
