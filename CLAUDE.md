# VeriSahay (Part 1): project rules

Read `docs/DECISIONS.md`, `docs/AI_GOVERNANCE.md` and `docs/PHASE3_REPORT.md` before planning. Private plans are kept outside this repository.
Never add them here.

**Current state (1 January 2027):** an API with fixed replies (contract 1.1), a page for people in `web/`, a connector for agents at `/mcp`, and an AI
layer. The real Gemini was asked only with made-up messages, see `docs/AI_SCORES.md`.
There is no doctor or lawyer reviewer. Every step has a source or the mark "own caution" in `app/sources.py`, and the
check may be at most 180 days old. Never write that an expert has reviewed the steps.
No real AI call, no paid use, no Azure sign-in and no deployment until Krishna approves that step. SQLite is allowed for
session labels.

Environment: Windows, PowerShell 5.1, Python 3.12 in `.venv`.

## Code structure
- Python and FastAPI. Keep logic in `app/core.py` and HTTP code in `app/main.py`, because the MCP
  server uses the same logic. `core.py` must not import FastAPI.
- Every endpoint is under `/v1`. Don't change the API contract without asking Krishna.

- After a change in `app/replies.py`, `app/sources.py`, `app/contacts.py` or any file in `web/`: `python -m scripts.build_page_data`. It writes the sources of
  the steps, the guides for no internet and the version of the offline copy.
- 112, 108 and 1098 stand in `web/index.html` and `web/about.html`, so that they need no script. A test compares them with `app/contacts.py`.
- Before a push: `python -m scripts.scan_secrets origin/main`.

## Safety
- Phone numbers live only in `app/contacts.py`. Never invent a number, a source or a medical step.
- Danger rules run on every message and can only raise urgency. Unclear means urgent.
- Always say that help has NOT been called.
- In critical cases 112 is in the first step, except violence, where moving to a safe place comes first
  and 112 is step 2, and a gas leak, where the call is step 4, from outside. 112 is always the first contact in a critical case.

## AI
- The AI returns labels from fixed lists. It never writes text for a user and can only raise urgency.
- Rules first. A critical reply, `/v1/triage` and a locked session store never wait for the AI.
- Ask it only with `USE_AI=1`, `allow_ai: true`, a user not known to be a child, and a text from `privacy.mask`.
- Tests use fakes, never a real call. A fake result is never shown as a score of an AI. Write "not measured yet".
- A used prompt file is never edited. The steps for a change are in `docs/AI_GOVERNANCE.md`.
- Only `app/ai/gemini.py` may import the Google package.

## Privacy and secrets
- Never log, store or return a user's message text, including in validation errors.
- Keys go in environment variables only.
- The page never stores or sends the location, and asks for it only after a tap. The offline copy holds files only, never a message or an answer.
- Use made-up test messages only, never real cases.
- Never put anyone's personal phone number, Aadhaar, bank detail or API key into code, tests or
  docs. Official public helplines are allowed, but in code they live only in `app/contacts.py`.
  Tests may refer to helpline numbers to check them. `app/replies.py` may mention helplines in its
  text, but a test must prove every number there exists in `app/contacts.py`.

## Way of working
- Work in small steps. Run the tests before saying something works, and show the result.
- Ask before adding a dependency, starting a new phase or committing.
- No Co-Authored-By, Generated-with or session lines in commits or PRs. One clear commit per approved
  step. Push only after I approve. Never force-push. Never make the repo public without asking.

## Commands
```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```