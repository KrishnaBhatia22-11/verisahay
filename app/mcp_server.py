"""The MCP connector at /mcp, so that an AI agent can use VeriSahay. HTTP code, like app/main.py.

Three tools with the same logic, limits and privacy rules as the API. It is off until MCP_KEY is set, and every request
needs that key. It never asks the AI: the consent of a user cannot be checked through another program.
Built with the official Python SDK: https://py.sdk.modelcontextprotocol.io/
"""

import asyncio
import contextlib
import hmac
import logging
from collections.abc import AsyncIterator
from typing import Annotated, Any

from fastapi import FastAPI
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from mcp.shared.exceptions import MCPError
from mcp.types import ToolAnnotations
from pydantic import Field
from starlette.datastructures import Headers
from starlette.routing import Route
from starlette.types import Receive, Scope, Send

from app import core
from app.contacts import EMERGENCY
from app.middleware import error_reply
from app.schemas import MAX_MESSAGE_LENGTH, ChatRequest, ChatResponse, ContactsResponse, IncidentType, Language, TriageResponse

KEY_HEADER = "X-API-Key"
# The package can log the names of tools, arguments and errors.
logging.getLogger("mcp").setLevel(logging.CRITICAL + 1)
logger = logging.getLogger("verisahay")

INSTRUCTIONS = (
    "First steps and official Indian helplines for an accident, a medical problem, violence, an unsafe home or online "
    "fraud. A test version, written from published sources, not reviewed by a doctor or lawyer. It has not called "
    f"anyone. In an emergency, tell the person to call {EMERGENCY.number} before you use a tool."
)
Message = Annotated[
    str, Field(description=f"What happened, in the person's own words. 1 to {MAX_MESSAGE_LENGTH} characters in English, Hindi or Hinglish.")
]
SessionId = Annotated[
    str | None, Field(description="The session_id of an earlier answer, if this message belongs to the same talk. Otherwise leave it out.")
]
ChosenLanguage = Annotated[Language | None, Field(description="Language of the answer. Leave it out to use the language of the message.")]
Incident = Annotated[IncidentType | None, Field(description="Leave it out to get all helplines.")]


# What an agent reads before it chooses a tool
GUIDANCE = f"""Get first steps and Indian helplines for something that happened to a person.

Use this when somebody describes a road accident, a medical problem, violence, an unsafe home or online fraud in
English, Hindi or Hinglish. Send their own words. For the answer to next_question, send the session_id too.

Do not use it for general questions, a diagnosis, legal advice or places outside India, and never let the
person wait for it: if anyone is in danger, tell them to call {EMERGENCY.number} first.

It has not called the police, an ambulance or anyone else. Show reply, every step, the contacts and the
notice without changing them. If urgency is "critical", show {EMERGENCY.number} first, except when the first step says to get
to a safe place. If discreet_mode is true, somebody at home may be dangerous: no sound and no pictures."""

TRIAGE = f"""Find out how urgent a message is. Fast, with word rules only. It gives no steps.

Use this before anything else if a message could be about danger, for example to decide whether another task may
go on. "critical" means: stop, and show {EMERGENCY.number} now.

Do not use it alone for a person who needs help: incident_get_guidance has the steps. The rules miss some
dangers, so "normal" never means "safe". If you are unsure, treat it as urgent and name {EMERGENCY.number}.

It has not called anyone."""

CONTACTS = f"""List official Indian helpline numbers, with what each one is for and where it was published.

Use this when a person only wants a number, such as the helpline for online fraud or for women.

Do not use it when they describe something that happened: incident_get_guidance also gives the steps. Do not
use it for numbers outside India.

It has not called any of these numbers, and nobody has test-called them. For any danger, call {EMERGENCY.number}."""


class PrivateMCPServer(MCPServer):
    """The package repeats refused arguments in its errors. This server answers with one fixed sentence."""

    async def call_tool(self, name: str, arguments: dict[str, Any], context: Any = None) -> Any:
        try:
            return await super().call_tool(name, arguments, context)
        except MCPError:
            raise  # a fault in the protocol, not in the arguments
        except Exception as error:
            logger.warning("mcp=refused error=%s", type(error).__name__)
        # Outside the except block, so that the first error, with its text, is not chained to ours.
        raise ToolError(
            f"Unknown tool, wrong arguments or a fault. The message must have 1 to {MAX_MESSAGE_LENGTH} characters. "
            f"In an emergency, call {EMERGENCY.number}."
        )


def build() -> MCPServer:
    server = PrivateMCPServer("VeriSahay", instructions=INSTRUCTIONS, log_level=None)

    @server.tool(description=GUIDANCE, annotations=ToolAnnotations(destructive_hint=False, open_world_hint=False))
    async def incident_get_guidance(message: Message, session_id: SessionId = None, language: ChosenLanguage = None) -> ChatResponse:
        request = ChatRequest(message=message, session_id=session_id, language=language)
        return await asyncio.to_thread(core.chat, request)

    @server.tool(description=TRIAGE, annotations=ToolAnnotations(destructive_hint=False, open_world_hint=False))
    async def incident_triage(message: Message, session_id: SessionId = None) -> TriageResponse:
        return await asyncio.to_thread(core.triage, ChatRequest(message=message, session_id=session_id))

    @server.tool(description=CONTACTS, annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False))
    async def incident_find_contacts(incident_type: Incident = None) -> ContactsResponse:
        return core.find_contacts(incident_type=incident_type)

    return server


class Connector:
    """Checks the key and hands the request on. The address exists only while the app runs."""

    def __init__(self, key: str) -> None:
        self._key = key.encode()
        self._inner: Any = None

    @contextlib.asynccontextmanager
    async def running(self) -> AsyncIterator[None]:
        server = build()
        # Every call needs the key, so the name of the host does not matter. Browsers are refused: no origin is allowed.
        security = TransportSecuritySettings(validate_host=False, allowed_origins=[])
        self._inner = server.streamable_http_app(
            stateless_http=True, json_response=True, transport_security=security, max_request_body_size=core.SETTINGS.max_body_bytes
        )
        async with server.session_manager.run():
            yield
        self._inner = None

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        given = Headers(scope=scope).get(KEY_HEADER, "").encode()
        if not hmac.compare_digest(given, self._key):
            await error_reply(scope, 401)(scope, receive, send)
        elif scope["method"] != "POST":
            await error_reply(scope, 405, {"Allow": "POST"})(scope, receive, send)
        elif self._inner is None:
            await error_reply(scope, 503)(scope, receive, send)
        else:
            await self._inner(scope, receive, send)


def add_connector(app: FastAPI, key: str) -> Connector:
    connector = Connector(key)
    app.router.routes.append(Route("/mcp", endpoint=connector, include_in_schema=False))
    return connector
