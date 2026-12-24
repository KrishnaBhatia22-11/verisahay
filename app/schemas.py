"""Request and response models for API contract 1.1. Must not import FastAPI."""

from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator

from app import settings

Language = Literal["english", "hindi", "hinglish"]
IncidentType = Literal[
    "road_accident",
    "medical_emergency",
    "violence",
    "domestic_violence",
    "cyber_fraud",
    "unknown",
]
Urgency = Literal["critical", "urgent", "normal"]
UserRole = Literal["victim", "witness", "family", "unknown"]
Stage = Literal["right_now", "next_24_hours", "next_weeks"]
MAX_MESSAGE_LENGTH = 2000
StateName = Annotated[str, Field(max_length=settings.CURRENT.max_state_length)]


class Model(BaseModel):
    # hide_input_in_errors keeps user text out of error strings, and so out of logs.
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)


class Contact(Model):
    name: str
    number: str
    use_for: str
    source: str
    last_checked: date


class Step(Model):
    order: int
    text: str


class ChatRequest(Model):
    session_id: str | None = None
    message: str = Field(min_length=1, max_length=MAX_MESSAGE_LENGTH, repr=False)
    language: Language | None = None
    state: StateName | None = None
    incident_type: IncidentType | None = None
    allow_ai: StrictBool = False  # the user agreed. Only a real true counts, not "yes" or 1

    @field_validator("message")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be blank")
        return value


class ChatResponse(Model):
    session_id: str
    mode: str
    language: Language
    incident_type: IncidentType
    user_role: UserRole
    urgency: Urgency
    stage: Stage
    reply: str
    steps: list[Step]
    contacts: list[Contact]
    next_question: str | None
    sources: list[str]
    discreet_mode: bool
    fallback_used: bool
    ai_used: bool  # an AI read this message, and its labels were used
    notice: str


class TriageResponse(Model):
    mode: str
    language: Language
    urgency: Urgency
    danger_signs: list[str]
    emergency_card: Contact
    call_now: str  # one sentence in the user's language
    notice: str


class ContactsResponse(Model):
    state: str | None
    state_supported: bool
    incident_type: IncidentType | None
    contacts: list[Contact]


class ErrorDetail(Model):
    code: str
    message: str
    trace_id: str


class ErrorResponse(Model):
    error: ErrorDetail