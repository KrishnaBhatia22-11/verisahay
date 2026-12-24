"""The GitHub Actions file must stay harmless: read-only, no secrets, no moving versions."""

import re
from pathlib import Path

import pytest

FOLDER = Path(__file__).parent.parent / ".github" / "workflows"


DEPLOY = FOLDER / "deploy-azure.yml"  # it must sign in to Azure, so it has its own, narrower test in test_azure.py


@pytest.mark.parametrize("file", sorted({*FOLDER.glob("*.y*ml")} - {DEPLOY}), ids=lambda file: file.name)
def test_a_workflow_can_only_read(file):
    text = re.sub(r"(?m)(^|\s)#.*$", "", file.read_text(encoding="utf-8"))
    assert re.findall(r"permissions:\s*\n\s+(.+)", text) == ["contents: read"]
    assert not re.search(r"write|secrets|GITHUB_TOKEN|pull_request_target|API_KEY|curl|--live", text)
    assert "persist-credentials: false" in text and "timeout-minutes:" in text
    used = re.findall(r"uses:\s*(\S+)", text)
    assert used and all(re.fullmatch(r"actions/[a-z-]+@[0-9a-f]{40}", name) for name in used)


def test_there_is_a_workflow():
    assert (FOLDER / "tests.yml").exists()
