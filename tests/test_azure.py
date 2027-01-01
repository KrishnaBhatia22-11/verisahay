"""The files for Azure. Nothing here talks to Azure, and nothing has been deployed: these are checks of the text."""

import importlib.util
import io
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
BICEP = (ROOT / "infra" / "main.bicep").read_text(encoding="utf-8")
CODE = re.sub(r"(?m)(^|\s)//.*$", "", BICEP)
DEPLOY = (ROOT / ".github" / "workflows" / "deploy-azure.yml").read_text(encoding="utf-8")
STEPS = re.sub(r"(?m)(^|\s)#.*$", "", DEPLOY)
GUIDE = (ROOT / "docs" / "AZURE.md").read_text(encoding="utf-8")
RESOURCES = dict(re.findall(r"^resource (\w+) '[^']+' = \{\n(.*?)^\}", CODE, re.S | re.M))


def test_no_secret_and_no_personal_data_in_the_files():
    for text in (BICEP, DEPLOY, GUIDE):
        assert not re.search(r"AIza|AQ\.\w{10}|password\s*[:=]\s*\S|publish-profile|creds:|secrets\.", text)
        assert not re.search(r"[\w.]+@(?!Microsoft\.KeyVault)[\w-]+\.(?:com|in|org)", text)
    ids = set(re.findall(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", BICEP + DEPLOY + GUIDE))
    assert ids == {"4633458b-17de-408a-b874-0445c86b69e6"}  # the public ID of the role "Key Vault Secrets User"


def test_the_careful_values_are_the_default():
    assert "param planSize string = 'F1'" in CODE and "param useAi bool = false" in CODE
    assert re.search(r"param budgetEmail string$", CODE, re.M)  # no address in the file
    app = RESOURCES["app"]
    for line in ("httpsOnly: true", "linuxFxVersion: 'PYTHON|3.12'", "minTlsVersion: '1.2'", "ftpsState: 'Disabled'", "type: 'SystemAssigned'"):
        assert line in app
    assert "'@Microsoft.KeyVault(VaultName=${vault.name};SecretName=${secretName})'" in app
    assert RESOURCES["noPasswordForDeployment"].count("allow: false") == RESOURCES["noPasswordForFtp"].count("allow: false") == 1
    assert "enableRbacAuthorization: true" in RESOURCES["vault"] and "enablePurgeProtection" not in CODE
    assert "contactEmails: [budgetEmail]" in RESOURCES["budget"]


def test_every_resource_that_can_have_tags_has_them():
    # The other types have no field for tags in the documentation of Microsoft.
    assert {name for name, text in RESOURCES.items() if "  tags: tags\n" in text} == {"plan", "vault", "app"}
    assert set(RESOURCES) == {"plan", "vault", "app", "noPasswordForDeployment", "noPasswordForFtp", "appMayReadSecrets", "budget"}


def test_the_app_knows_every_setting_and_the_start_command_fits():
    from dataclasses import fields

    from app.settings import Settings, load

    names = set(re.findall(r"name: '([A-Z_]+)'", CODE)) - {"SCM_DO_BUILD_DURING_DEPLOYMENT"}
    assert names == {"SERVE_PAGE", "REQUESTS_PER_MINUTE", "USE_AI", "GEMINI_MODEL", "GEMINI_API_KEY", "MCP_KEY"}
    assert names <= {field.name.upper() for field in fields(Settings)}
    found, wrong = load({"SERVE_PAGE": "1", "REQUESTS_PER_MINUTE": "600", "USE_AI": "0", "GEMINI_MODEL": "", "GEMINI_API_KEY": "@Microsoft.KeyVault(VaultName=x;SecretName=y)", "MCP_KEY": "@Microsoft.KeyVault(VaultName=verisahay;SecretName=mcp-key)"})
    # A missing secret arrives as this text. It must never become a key that anybody can guess.
    assert found.serve_page and found.gemini_api_key == found.mcp_key == "" and wrong == ["MCP_KEY", "GEMINI_API_KEY"]
    assert "python -m uvicorn app.main:app --host 0.0.0.0 --port 8000" in CODE


def test_brackets_fit():
    for open_, close in ("{}", "[]", "()"):
        assert CODE.count(open_) == CODE.count(close)


# --- the workflow


def test_the_deployment_starts_only_by_hand():
    assert re.search(r"^on:\n  workflow_dispatch:\n\n", STEPS, re.M)
    assert not re.search(r"\b(push|pull_request|schedule|workflow_run):", STEPS)


def test_it_has_as_few_rights_as_possible():
    assert re.search(r"^permissions:\n  contents: read\n", STEPS, re.M)
    assert re.findall(r"[\w-]+: write", STEPS) == ["id-token: write"]
    assert STEPS.index("id-token: write") > STEPS.index("  deploy:")  # only in the last job
    assert STEPS.count("actions/checkout@") == STEPS.count("persist-credentials: false") == 2
    assert STEPS.count("timeout-minutes:") == STEPS.count("runs-on:") == 3


def test_every_action_is_pinned_to_a_commit():
    used = re.findall(r"uses:\s*(\S+)", DEPLOY)
    assert len(used) == 6 and all(re.fullmatch(r"(actions|azure)/[a-z-]+@[0-9a-f]{40}", name) for name in used)


def test_the_order_is_values_then_tests_then_deployment():
    assert "needs: values" in STEPS and "needs: tests" in STEPS
    places = [STEPS.index(part) for part in ("for name in AZURE_CLIENT_ID", "python -m pytest -q\n", "app.zip app web", "azure/login@", "azure/webapps-deploy@", "check_health.py")]
    assert places == sorted(places)


def test_a_missing_value_stops_it_with_a_clear_message():
    names = {"AZURE_CLIENT_ID", "AZURE_TENANT_ID", "AZURE_SUBSCRIPTION_ID", "AZURE_WEBAPP_NAME"}
    assert set(re.findall(r"vars\.(\w+)", STEPS)) == names == set(re.findall(r"for name in ([\w ]+);", STEPS)[0].split())
    assert "Nothing was deployed" in STEPS and all(f"`{name}`" in GUIDE for name in names)
    script = STEPS.split("run: |")[1].split("tests:")[0]
    assert "${{" not in script  # a value never becomes part of the script


# --- the check after a deployment


@pytest.fixture
def health(monkeypatch):
    spec = importlib.util.spec_from_file_location("check_health", ROOT / ".github" / "check_health.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module.time, "sleep", lambda _s: None)
    return module


def test_the_health_check(health, monkeypatch, capsys):
    from app.core import SCHEMA_VERSION

    assert health.expected() == SCHEMA_VERSION
    answers = [OSError(), "not json", '{"status": "ok", "schema_version": "0.9"}', f'{{"status": "ok", "schema_version": "{SCHEMA_VERSION}"}}']
    asked = []

    def server(address, timeout):
        asked.append(address)
        found = answers.pop(0)
        if isinstance(found, Exception):
            raise found
        return io.BytesIO(found.encode())

    monkeypatch.setattr(health.urllib.request, "urlopen", server)
    assert health.main("http://a.example/") == 0 and asked == ["https://a.example/v1/health"] * 4
    answers.extend([OSError()] * health.TRIES)
    assert health.main("https://a.example") == 1 and "::error::" in capsys.readouterr().out
    assert health.main("") == 1


def test_the_guide_is_honest_and_links_the_sources():
    assert "Nothing has been deployed or tested on Azure yet" in GUIDE and "Bicep CLI 0.50.24" in GUIDE and "Bicep CLI 0.50.24" in BICEP
    assert "never been deployed" in BICEP and "`USE_AI` stays `0` on every public address" in GUIDE
    assert "az group delete" in GUIDE and "az keyvault purge" in GUIDE
    assert len(set(re.findall(r"https://(?:learn|azure)\.microsoft\.com/\S+", GUIDE))) >= 10
