# Connect an AI agent to VeriSahay (MCP)

For people who build another agent or a central hub. **A test version, not ready for real emergencies. Always show your users 112.**
If your own code decides when to ask, use the [API](API_GUIDE.md). If an AI agent decides, use MCP. Both run the same code and
give the same answers. A test compares them.

| | |
| --- | --- |
| Address | `http://127.0.0.1:8000/mcp` (streamable HTTP, JSON answers, no stream) |
| Key | Header `X-API-Key`. Every request needs it |
| Package | The official Python SDK, `mcp` 2.4.0. Tested with its own client over HTTP |

## Switch it on

It does not exist until `MCP_KEY` is set. The key must have 24 to 200 letters, digits, `.`, `_` or `-`. With any other value the address
stays closed, and the log names the setting, never its value.

```powershell
$env:MCP_KEY = [guid]::NewGuid().ToString("N") + [guid]::NewGuid().ToString("N")
.\.venv\Scripts\python.exe -m uvicorn app.main:app
```

Keep the key on a server. Never put it into a web page or into Git.

## The tools

| Tool | Input | Use it |
| --- | --- | --- |
| `incident_get_guidance` | `message`, and if wanted `session_id`, `language` | Somebody describes what happened. Same answer as `POST /v1/chat` |
| `incident_triage` | `message`, and if wanted `session_id` | Only to find out how urgent a message is. Same answer as `POST /v1/triage` |
| `incident_find_contacts` | `incident_type`, or nothing for all | Somebody only wants a number |

- Show `reply`, all `steps`, `contacts` and `notice` without changing them.
- If `urgency` is `critical`, show 112 first, except when the first step says to get to a safe place.
- If `discreet_mode` is true, somebody at home may be dangerous. No sound, no pictures, no message with a preview.
- To send the answer to `next_question`, add the `session_id`. Labels are kept for at most 60 minutes, the message never.
- "normal" does not mean "safe". The rules miss some dangers, see the results in the [README](../README.md).

## Try it

```python
import asyncio, os
import httpx2
from mcp import Client
from mcp.client.streamable_http import streamable_http_client


async def main():
    async with httpx2.AsyncClient(headers={"X-API-Key": os.environ["MCP_KEY"]}) as http:
        async with Client(streamable_http_client("http://127.0.0.1:8000/mcp", http_client=http)) as client:
            result = await client.call_tool("incident_get_guidance", {"message": "My father has chest pain"})
            print(result.structured_content["urgency"], result.structured_content["steps"][0])


asyncio.run(main())
```

## Errors

| What | Meaning |
| --- | --- |
| 401 | The key is missing or wrong |
| 403 | The request came from a web page. Browsers are refused |
| 405 | Only `POST` is used |
| 413, 429 | Too large, or too many requests. The limits are shared with the API |
| A tool result with `is_error` | An unknown tool, a wrong argument or a fault. One fixed sentence that names 112 |

No error repeats the message, an argument or the key.

## What it does not do

- It never asks the AI, also if the server has one. Another program cannot prove that the user agreed.
- It has one key for everybody. There are no accounts and no rights for single tools.
- It was tested with the Python client only, not with Claude, ChatGPT or another product, and never on a public address.
