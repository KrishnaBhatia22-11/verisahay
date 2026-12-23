"""HTTP layer. Logic belongs in app/core.py."""

from fastapi import FastAPI

from app import core

app = FastAPI(title="VeriSahay Incident Agent", version=core.SCHEMA_VERSION)


@app.get("/v1/health")
def get_health() -> dict[str, str]:
    return core.health()