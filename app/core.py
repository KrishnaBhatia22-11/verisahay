"""Application logic. Must not import FastAPI: an MCP server will reuse this module."""

MODE = "mock"
SCHEMA_VERSION = "1.0"


def health() -> dict[str, str]:
    return {"status": "ok", "mode": MODE, "schema_version": SCHEMA_VERSION}