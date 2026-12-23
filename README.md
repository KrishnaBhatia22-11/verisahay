# VeriSahay, Part 1: Incident Agent (mock)

An API that gives fixed first steps and official Indian helplines when someone reports an incident: a road
accident, a medical emergency, violence, domestic violence or cyber fraud. It understands some English, Hindi
and Hinglish.

> **In a real emergency in India, call 112.** This is a mock for development, not for real emergencies. Replies are
> fixed, there is no AI yet, and the steps are **not medically reviewed**. The app never calls anyone.

This is my own project, and it is still in development. The basic version is finished:
[verisahay-basic](https://github.com/KrishnaBhatia22-11/verisahay-basic).

## How it works

```mermaid
flowchart LR
    U[Message] --> T["POST /v1/triage"]
    U --> C["POST /v1/chat"]
    T --> R[Word rules]
    C --> R
    R --> S[("Session: labels only, in memory or SQLite")]
    R --> D{Danger found?}
    D -- yes --> K["critical: 112 is the first contact"]
    D -- no or unclear --> N["urgent, or normal if old and known"]
    K --> F[Fixed replies and checked contacts]
    N --> F
    F --> A[Answer]
```

- Danger rules read every message. They can only raise the urgency, and a critical session stays critical.
- An unclear message counts as urgent.
- Phone numbers live only in `app/contacts.py`, each with its source and the date it was checked.
- Message text is never logged, stored or returned. Sessions keep labels only, for 60 minutes.

| File | Job |
| --- | --- |
| `app/main.py`, `app/middleware.py` | HTTP, errors, trace IDs, the one log line |
| `app/core.py` | The logic. Does not know HTTP, so that an MCP server can use it later |
| `app/rules.py`, `more_danger.py`, `danger_by_meaning.py` | Danger and incident rules |
| `app/people.py`, `feelings.py`, `vehicles.py`, `questions.py` | Who needs help, feelings, car damage, answers |
| `app/replies.py`, `app/contacts.py` | Fixed texts and helplines |
| `app/sessions.py`, `app/store.py` | Session labels in memory, or in a SQLite file with memory as the fallback |
| `app/limits.py`, `app/settings.py` | Limits for size and requests, settings |
| `app/sources.py` | Source, reviewer and date of every contact and guide |
| `app/privacy.py` | Hides personal numbers. Not used yet, because no text leaves the server |

## Run it

Windows PowerShell and Python 3.12:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
.\.venv\Scripts\python.exe -m pytest
```

Then open `http://127.0.0.1:8000/docs`. For the frontend and all settings, read [docs/API_GUIDE.md](docs/API_GUIDE.md).

Other checks, each started with `.\.venv\Scripts\python.exe -m`:

| Script | What it does |
| --- | --- |
| `scripts.check_sources` | Lists contacts and guides that are old or not reviewed |
| `scripts.break_on_purpose` | Breaks a copy of the code in 133 ways. The tests must notice each one ([results](docs/TEST_THE_TESTS.md)) |
| `scripts.random_conversations` | Plays 20,000 random conversations |
| `scripts.human_messages` | Checks, locks and scores messages written by other people |
| `scripts.measure` | Response time and memory |

More: [decisions](docs/DECISIONS.md), [threat model](docs/THREAT_MODEL.md), [plan for Phase 3](docs/PHASE3_PLAN.md),
[Phase 2 report](docs/PHASE2_REPORT.md).

## Test results (23 December 2026)

- Automated tests: **3200 passed, 0 failed**. They show that the code does what we expect. They do not show
  that it is safe for real use.
- The tests were tested too: 133 deliberate mistakes in the code were all noticed, after missing tests were added.
- First scores on made-up messages that the rules had never seen, 40 in each set:

| Set | Self-harm found with the right reply | Other dangers found | False alarms on harmless messages |
| --- | --- | --- | --- |
| Start | 0 of 12 | 4 of 10 | 5 of 10 |
| Round 1 | 3 of 12 | 3 of 10 | 7 of 10 |
| Round 2 | 4 of 12 | 4 of 10 | 5 of 10 |
| Round 3 | 5 of 12 | 7 of 10 | 3 of 10 |

The sets differ, so a better score may partly mean easier messages. Every miss is listed in
[docs/SAFETY_REPORT.md](docs/SAFETY_REPORT.md).

## Honest limits

- **Word rules miss many real messages**, more than half of the self-harm messages in the last set. For this
  reason the "unknown" reply also shows 112 and Tele-MANAS (14416).
- The same author (an AI assistant) wrote the rules and the test messages, so the scores are not independent.
- No doctor, lawyer or language expert has reviewed the steps. Nobody has test-called the helplines.
- There are many false alarms, such as "this exam is killing me". That is on purpose: a missed danger is worse.
- Only national helplines. There is no login. Sessions are lost on restart, unless `SESSION_DB` is set.
