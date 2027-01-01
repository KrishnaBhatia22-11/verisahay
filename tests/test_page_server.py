"""app/page.py: the app delivers web/ itself, only if SERVE_PAGE is on."""

import re

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app import page
from tests.test_chat import client


@pytest.fixture(scope="module")
def web():
    app = FastAPI(docs_url=None)
    page.add_page(app)
    with TestClient(app) as found:
        yield found


def test_it_is_off_by_default():
    assert client.get("/").status_code == client.get("/index.html").status_code == client.get("/app.js").status_code == 404


def test_page_and_api_have_one_address(web):
    html = web.get("/").text
    assert html == web.get("/index.html").text
    assert '<meta name="api" content="">' in html and "connect-src 'self';" in html
    assert "127.0.0.1" not in html and "localhost" not in html


@pytest.mark.parametrize("path, kind", [("/", "text/html"), ("/app.js", "text/javascript"), ("/texts.js", "text/javascript"), ("/steps.js", "text/javascript"), ("/style.css", "text/css"), ("/art/bob.svg", "image/svg+xml")])
def test_the_security_headers_are_on_every_file(web, path, kind):
    found = web.get(path)
    assert found.status_code == 200 and found.headers["content-type"].startswith(kind)
    for name, value in page.HEADERS.items():
        assert found.headers[name] == value
    policy = found.headers["content-security-policy"]
    assert policy.startswith("default-src 'none'") and "frame-ancestors 'none'" in policy
    assert "unsafe" not in policy and "*" not in policy and "http" not in policy


def test_every_file_that_the_page_needs_is_there(web):
    html = web.get("/").text + web.get("/app.js").text
    names = re.findall(r'(?:src|href)="([\w/-]+\.\w+)"', html) + re.findall(r'"(art/[\w-]+\.svg)"', html)
    names += re.findall(r'url\("([^"]+)"\)', web.get("/style.css").text)
    assert len(names) > 10 and all(web.get(f"/{name}").status_code == 200 for name in names)


@pytest.mark.parametrize("path", ["/../README.md", "/..%2fREADME.md", "/%2e%2e/app/core.py", "/art/../../.gitignore", "/.env", "/fonts", "/art/", "/fonts/OFL-Anek.txt", "//etc/passwd", "/C:/Windows/win.ini"])
def test_nothing_else_can_be_read(web, path):
    assert web.get(path).status_code == 404


def test_only_reading(web):
    assert web.post("/").status_code == 405 and web.get("/openapi.json").json()["paths"] == {}


def test_a_page_with_another_policy_is_refused():
    with pytest.raises(ValueError):
        page.same_address('<meta name="api" content="http://a.example"> connect-src http://b.example;')
