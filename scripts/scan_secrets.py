"""Look for keys, private addresses and personal data in the files that Git knows, and in new commits.

Run from the project folder:
    python -m scripts.scan_secrets               every file that is committed or staged
    python -m scripts.scan_secrets origin/main   also every line that was added since then, even if a later commit removed it

It prints the file, the line and the kind of finding. It never prints the finding itself, because the log on GitHub is public.
"""

import re
import subprocess
import sys

# The patterns are written in two parts, so that this file does not find itself.
KINDS = {
    "Google key": r"AIza" r"[\w-]{30,}|\bAQ\." r"[\w-]{20,}",
    "GitHub token": r"\bgh[pousr]_" r"\w{30,}|github_pat_" r"\w{30,}",
    "AWS key": r"\bAKIA" r"[0-9A-Z]{16}\b",
    "other API key": r"\bsk-" r"[\w-]{20,}|\bxox[abprs]-" r"[\w-]{10,}",
    "private key": r"-----BEGIN " r"[A-Z ]*PRIVATE KEY",
    "value of a secret": r"(?i)\b(?:GEMINI_API_KEY|MCP_KEY|GOOGLE_API_KEY|AccountKey|client_secret)\b[\"']?\s*[=:]\s*[\"']?[A-Za-z0-9+/_-]{24,}",
    "email address": r"[\w.+-]+@(?!(?:example|[\w-]+\.example)\b)[\w-]+\.(?:com|in|org|net|co|io|edu)\b",
    "folder of a person": r"(?i)\bC:[\\/]+Users[\\/]+(?!<|you\b|name\b)\w+",
    "Indian mobile number": r"(?<![\d.])(?:\+91[ -]?)?[6-9]\d{9}(?![\d.])",
}
# Made-up examples in the tests, and addresses that are public on purpose. Every line here was read by hand.
ALLOWED_FILES = {
    "email address": ("tests/", "web/fonts/OFL"),
    "Indian mobile number": ("tests/", "scripts/"),
    "value of a secret": ("tests/",),
    "folder of a person": ("docs/AZURE_FIRST_DEPLOY.md",),
}
NEVER = re.compile(r"(?:^|/)(?:\.env(?!\.example$)[^/]*|private/.*|results/.*|.*\.(?:db|pem|pfx|key))$")
_PATTERNS = {kind: re.compile(pattern) for kind, pattern in KINDS.items()}


def kinds_in(file: str, line: str) -> list[str]:
    return [kind for kind, pattern in _PATTERNS.items() if not file.startswith(ALLOWED_FILES.get(kind, ())) and pattern.search(line)]


def _git(*arguments: str) -> str:
    return subprocess.run(["git", *arguments], capture_output=True, check=True, encoding="utf-8", errors="replace").stdout


def in_files() -> list[str]:
    found = []
    for file in _git("ls-files").splitlines():
        if NEVER.search(file):
            found.append(f"{file}: this file must not be in Git")
            continue
        text = _git("show", f":{file}")
        found += [f"{file}:{number}: {kind}" for number, line in enumerate(text.splitlines(), 1) for kind in kinds_in(file, line)]
    return found


def in_commits(since: str) -> list[str]:
    found, file, commit = [], "", ""
    for line in _git("log", "-p", "--no-color", "--format=commit %h", f"{since}..HEAD").splitlines():
        if line.startswith("commit "):
            commit = line[7:]
        elif line.startswith("+++ b/"):
            file = line[6:]
            if NEVER.search(file):
                found.append(f"commit {commit}, {file}: this file must not be in Git")
        elif line.startswith("+"):
            found += [f"commit {commit}, {file}: {kind}" for kind in kinds_in(file, line[1:])]
    return sorted(set(found))


def main(arguments: list[str]) -> int:
    found = in_files() + (in_commits(arguments[0]) if arguments else [])
    print("\n".join(found) or "Nothing found.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
