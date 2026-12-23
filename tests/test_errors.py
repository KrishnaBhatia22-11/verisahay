import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import add_error_handlers, app
from app.schemas import ChatRequest

SECRET = "made-up-secret-text"
client = TestClient(app)

# No endpoint takes a body yet, so check the shared handler on a small throwaway app.
body_app = FastAPI()
add_error_handlers(body_app)


@body_app.post("/echo")
def echo(request: ChatRequest) -> dict[str, bool]:
    return {"ok": True}


body_client = TestClient(body_app)


def check_error(response):
    assert response.status_code == 422
    assert SECRET not in response.text
    body = response.json()
    assert set(body) == {"error"}
    assert set(body["error"]) == {"code", "message", "trace_id"}
    assert body["error"]["code"] == "invalid_request"
    assert body["error"]["trace_id"]
    return body["error"]


def test_invalid_type_is_named_but_not_repeated():
    error = check_error(client.get("/v1/contacts", params={"type": SECRET}))

    assert "type" in error["message"]


def test_each_error_gets_its_own_trace_id():
    first = check_error(client.get("/v1/contacts", params={"type": SECRET}))
    second = check_error(client.get("/v1/contacts", params={"type": SECRET}))

    assert first["trace_id"] != second["trace_id"]


@pytest.mark.parametrize(
    "body, named",
    [
        ({"message": SECRET + "a" * 2000}, "message"),
        ({"message": [SECRET]}, "message"),
        ({}, "message"),
        ({"message": "ok", "language": SECRET}, "language"),
        ({"message": "ok", "incident_type": SECRET}, "incident_type"),
        ({"message": "ok", SECRET: "x"}, "unknown field"),
        ([SECRET], "body"),
    ],
)
def test_bad_bodies_name_the_field_only(body, named):
    error = check_error(body_client.post("/echo", json=body))

    assert named in error["message"]


def test_several_wrong_fields_are_all_named():
    error = check_error(body_client.post("/echo", json={"message": " ", "language": SECRET}))

    assert "message" in error["message"] and "language" in error["message"]


def test_broken_json_is_not_repeated():
    response = body_client.post(
        "/echo", content='{"message": "' + SECRET, headers={"Content-Type": "application/json"}
    )

    assert "body" in check_error(response)["message"]


def test_api_docs_show_our_error_shape():
    responses = client.get("/openapi.json").json()["paths"]["/v1/contacts"]["get"]["responses"]

    schema = responses["422"]["content"]["application/json"]["schema"]
    assert schema["$ref"].endswith("/ErrorResponse")