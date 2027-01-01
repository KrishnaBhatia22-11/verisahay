"""The scanner must find what it is for. All keys here are made up, and they are put together only when the test runs."""

import subprocess

import pytest

from scripts import scan_secrets

FINDS = {
    "Google key": "AIza" + "Sy" + "a1B2" * 9,
    "GitHub token": "ghp_" + "a1B2" * 9,
    "AWS key": "AKIA" + "ABCD1234" * 2,
    "other API key": "sk-" + "a1b2" * 8,
    "private key": "-----BEGIN " + "RSA PRIVATE KEY-----",
    "value of a secret": "GEMINI_API_KEY" + "=" + "a1B2" * 8,
    "email address": "somebody" + "@" + "gmail.com",
    "folder of a person": "C:" + "\\Users\\" + "somebody",
    "Indian mobile number": "98765" + "43210",
}


@pytest.mark.parametrize("kind", scan_secrets.KINDS)
def test_it_finds_every_kind(kind):
    assert kind in scan_secrets.kinds_in("docs/A.md", f"x = '{FINDS[kind]}' # text")


@pytest.mark.parametrize("line", ["GEMINI_API_KEY=", "name: 'GEMINI_API_KEY'", "call 14490 or 112", "me@example.com", "actions/checkout@3d3c42e5aac5", "<your email>", "a" * 40])
def test_it_leaves_normal_lines_alone(line):
    assert scan_secrets.kinds_in("docs/A.md", line) == []


@pytest.mark.parametrize("file, bad", [(".env", True), ("app/.env.local", True), (".env.example", False), ("private/INTERVIEW.md", True), ("results/a.jsonl", True), ("x/sessions.db", True), ("app/core.py", False)])
def test_some_files_never_belong_in_git(file, bad):
    assert bool(scan_secrets.NEVER.search(file)) is bad


def test_it_reads_commits_and_never_prints_the_finding(tmp_path, monkeypatch, capsys):
    def git(*arguments):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *arguments], cwd=tmp_path, check=True, capture_output=True)

    monkeypatch.chdir(tmp_path)
    git("init", "-q")
    (tmp_path / "a.txt").write_text("one\n")
    git("add", "."), git("commit", "-qm", "1"), git("tag", "start")
    (tmp_path / "a.txt").write_text(FINDS["Google key"])
    git("add", "."), git("commit", "-qm", "2")
    (tmp_path / "a.txt").write_text("clean again\n")
    git("add", "."), git("commit", "-qm", "3")
    assert scan_secrets.main([]) == 0
    assert scan_secrets.main(["start"]) == 1  # a later commit does not hide it
    printed = capsys.readouterr().out
    assert "a.txt: Google key" in printed and FINDS["Google key"] not in printed
