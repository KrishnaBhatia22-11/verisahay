import pytest
from pydantic import ValidationError

from app.schemas import (
    ChatRequest,
    ChatResponse,
    Contact,
    ErrorResponse,
    TriageResponse,
)

CONTACT = {
    "name": "Emergency",
    "number": "112",
    "use_for": "Police, fire, medical",
    "source": "https://india.gov.in/directory/helpline",
    "last_checked": "2026-12-23",
}

# The example of API contract 1.0, plus the approved fields "language" and, from 1.1, "ai_used".
CHAT_RESPONSE = {
    "session_id": "abc123",
    "mode": "mock",
    "language": "hinglish",
    "incident_type": "road_accident",
    "user_role": "witness",
    "urgency": "critical",
    "stage": "right_now",
    "reply": "Abhi 112 call karo. Saaf kapde se zakhm ko zor se dabao.",
    "steps": [
        {"order": 1, "text": "112 call karo aur location batao"},
        {"order": 2, "text": "Zakhm par lagataar dabaav rakho"},
    ],
    "contacts": [CONTACT],
    "next_question": "Kya woh hosh mein hai aur saans le raha hai?",
    "sources": ["guide:bleeding-control"],
    "discreet_mode": False,
    "fallback_used": False,
    "ai_used": False,
    "notice": "This app has not called the police or an ambulance.",
}

TRIAGE_RESPONSE = {
    "mode": "mock",
    "language": "hinglish",
    "urgency": "critical",
    "danger_signs": ["heavy bleeding"],
    "emergency_card": CONTACT,
    "call_now": "Abhi 112 par call karein aur batayein ki aap kahan hain.",
    "notice": "This app has not called the police or an ambulance.",
}

ALLOWED = {
    "language": ["english", "hindi", "hinglish"],
    "incident_type": [
        "road_accident",
        "medical_emergency",
        "violence",
        "domestic_violence",
        "cyber_fraud",
        "unknown",
    ],
    "urgency": ["critical", "urgent", "normal"],
    "user_role": ["victim", "witness", "family", "unknown"],
    "stage": ["right_now", "next_24_hours", "next_weeks"],
}


def test_request_needs_only_a_message():
    request = ChatRequest(message="made-up test message")

    assert request.model_dump() == {
        "session_id": None,
        "message": "made-up test message",
        "language": None,
        "state": None,
        "incident_type": None,
        "allow_ai": False,
    }


@pytest.mark.parametrize("message", ["a", "a" * 2000, "  padded  ", "खून बह रहा है"])
def test_valid_messages_are_kept_unchanged(message):
    assert ChatRequest(message=message).message == message


@pytest.mark.parametrize("message", ["", " ", "\n\t ", "a" * 2001, None, 5])
def test_invalid_messages(message):
    with pytest.raises(ValidationError):
        ChatRequest(message=message)


def test_message_is_required():
    with pytest.raises(ValidationError):
        ChatRequest()


@pytest.mark.parametrize(
    "extra", [{"language": "tamil"}, {"incident_type": "flood"}, {"surprise": "x"}]
)
def test_request_rejects_bad_values_and_unknown_fields(extra):
    with pytest.raises(ValidationError):
        ChatRequest(message="made-up test message", **extra)


def test_message_text_is_hidden_from_repr_and_error_text():
    secret = "made-up-secret-text"
    assert secret not in repr(ChatRequest(message=secret))

    with pytest.raises(ValidationError) as caught:
        ChatRequest(message=secret + "a" * 2000)
    assert secret not in str(caught.value)


def test_chat_response_round_trips_the_contract_example():
    assert ChatResponse(**CHAT_RESPONSE).model_dump(mode="json") == CHAT_RESPONSE


@pytest.mark.parametrize(
    "field, value", [(field, value) for field, values in ALLOWED.items() for value in values]
)
def test_every_allowed_value_is_accepted(field, value):
    ChatResponse(**{**CHAT_RESPONSE, field: value})


@pytest.mark.parametrize("field", ALLOWED)
def test_values_outside_the_list_are_rejected(field):
    with pytest.raises(ValidationError):
        ChatResponse(**{**CHAT_RESPONSE, field: "something_else"})


def test_triage_response_round_trips():
    assert TriageResponse(**TRIAGE_RESPONSE).model_dump(mode="json") == TRIAGE_RESPONSE


@pytest.mark.parametrize("field", TRIAGE_RESPONSE)
def test_triage_response_needs_every_field(field):
    data = {key: value for key, value in TRIAGE_RESPONSE.items() if key != field}
    with pytest.raises(ValidationError):
        TriageResponse(**data)


@pytest.mark.parametrize("field", CONTACT)
def test_contact_needs_every_field(field):
    data = {key: value for key, value in CONTACT.items() if key != field}
    with pytest.raises(ValidationError):
        Contact(**data)


def test_call_now_is_a_sentence_not_a_boolean():
    with pytest.raises(ValidationError):
        TriageResponse(**{**TRIAGE_RESPONSE, "call_now": True})


def test_error_shape():
    data = {"error": {"code": "invalid_request", "message": "Check: type", "trace_id": "abc"}}
    assert ErrorResponse(**data).model_dump() == data