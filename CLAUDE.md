# VeriSahay (Part 1): project rules

Read `docs/DECISIONS.md` and `docs/PHASE2_REPORT.md` before planning. Private plans are kept outside this repository.
Never add them here.

**Current state: Phases 1 and 2 are built.** A mock API with fixed replies.
There is no doctor or lawyer reviewer. Every step has a source or the mark "own caution" in `app/sources.py`, and the
check may be at most 180 days old. Never write that an expert has reviewed the steps.
No AI calls until Krishna approves Phase 3, and no paid use. SQLite is allowed for session labels. No deployment.

Environment: Windows, PowerShell 5.1, Python 3.12 in `.venv`.

## Code structure
- Python and FastAPI. Keep logic in `app/core.py` and HTTP code in `app/main.py`, because an MCP
  server will reuse the logic later. `core.py` must not import FastAPI.
- Every endpoint is under `/v1`. Don't change the API contract without asking Krishna.

## Safety
- Phone numbers live only in `app/contacts.py`. Never invent a number, a source or a medical step.
- Danger rules run on every message and can only raise urgency. Unclear means urgent.
- Always say that help has NOT been called.
- In critical cases 112 is in the first step, except violence, where moving to a safe place comes first
  and 112 is step 2, and a gas leak, where the call is step 4, from outside. 112 is always the first contact in a critical case.

## Privacy and secrets
- Never log, store or return a user's message text, including in validation errors.
- Keys go in environment variables only.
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