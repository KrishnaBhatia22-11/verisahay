"""After a deployment: does /v1/health answer with the version of this code? The free size starts slowly, so it waits."""

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

TRIES, SECONDS = 20, 15


def expected() -> str:
    source = (Path(__file__).parent.parent / "app" / "core.py").read_text(encoding="utf-8")
    return re.search(r'^SCHEMA_VERSION = "([\d.]+)"$', source, re.M)[1]


def is_healthy(address: str) -> bool:
    try:
        with urllib.request.urlopen(f"{address}/v1/health", timeout=30) as response:
            body = json.load(response)
    except (OSError, ValueError):
        return False
    return body.get("status") == "ok" and body.get("schema_version") == expected()


def main(address: str) -> int:
    address = re.sub(r"^http://", "https://", address.strip().rstrip("/"))
    if not address.startswith("https://"):
        print("::error::Azure gave no address, so nothing could be checked.")
        return 1
    for _ in range(TRIES):
        if is_healthy(address):
            print(f"{address} answers with version {expected()}.")
            return 0
        time.sleep(SECONDS)
    print("::error::The app does not answer with the new version. See docs/AZURE.md, 'If something goes wrong'.")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
