# VeriSahay

VeriSahay shows fixed first steps and official Indian helplines when somebody writes what happened: a road accident, a medical emergency, violence,
an unsafe home, online fraud or thoughts of hurting oneself. It reads English, Hindi and Hinglish, and it has a page for people, an API for programs and a connector for AI agents.

> **In a real emergency in India, call 112.** This is a test version, not for real emergencies. The steps are **written from published sources and not
> reviewed by a doctor or lawyer**. The app never calls anyone. The AI is off until a person agrees.

![Three phone screens: the start page, step 3 of a road accident with a picture, and the start page in Hindi with dark colours](docs/images/page.png)

More pictures: [on a computer](docs/images/computer.png), [the About page with the test results](docs/images/about.png). A talk for it: [demo in 2 minutes](docs/DEMO.md).

My own project, still in development. An earlier, basic version: [verisahay-basic](https://github.com/KrishnaBhatia22-11/verisahay-basic).

## How it works

```mermaid
flowchart LR
    P[Page for people] --> T & C
    A[AI agent with a key] --> X["/mcp"] --> R
    T["POST /v1/triage"] --> R[Word rules]
    C["POST /v1/chat"] --> R
    R --> S[("Session: labels only, in memory or SQLite")]
    R --> D{Danger found?}
    D -- yes --> K["critical: 112 first"]
    D -- no or unclear --> Q{"Chat, AI switched on and user agreed?"}
    Q -- no --> F
    Q -- yes --> M[Hide personal numbers]
    M --> G["Gemini: labels only, at most 4 seconds"]
    G --> J["Join: can only add danger"]
    J --> F
    K --> F[Fixed replies and checked contacts]
    F --> O[Answer]
```

- **Rules first.** They read every message and can only raise the urgency. A critical reply never waits for an AI. Unclear counts as urgent.
- **The AI only sorts.** It returns labels from fixed lists. It writes no text and cannot lower the urgency. If it fails, the rules answer alone.
  [Rules for the AI](docs/AI_GOVERNANCE.md).
- **Every number and almost every step has a source** and the date it was checked. Our own cautions are marked as our own. The page shows it under
  "Why this step?".
- **Message text is never logged, stored or returned.** Sessions keep labels only, for 60 minutes.
- **112, 108 and 1098 are always on the screen,** also without internet, after an error and without JavaScript. Nothing is called by itself.
- **After one visit the page works without internet:** six choices with steps, pictures and helplines. The word rules run on the server, so without internet
  a message is not judged. The page then names 112 and shows the choices.
- **"Where am I?"** shows the coordinates to read out to 112. Only after a tap, and they are never stored or sent to the server.
- **Violence at home is quiet:** no pictures, no sound, no offline copy, and "Hide this page" is always there.

## Run it

Windows PowerShell and Python 3.12:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
$env:SERVE_PAGE = "1"
.\.venv\Scripts\python.exe -m uvicorn app.main:app
.\.venv\Scripts\python.exe -m pytest
```

After the fourth line, open <http://127.0.0.1:8000>. The API is described at `/docs` and in [docs/API_GUIDE.md](docs/API_GUIDE.md), the page in
[docs/WEB_PAGE.md](docs/WEB_PAGE.md), the connector for agents in [docs/CONNECT.md](docs/CONNECT.md). Run the last line in a second window.

## Measured results (1 January 2027)

All messages are made up, and **the same AI assistant wrote the rules, the prompt and the messages.** So the scores are not independent.

**Does the AI help?** 60 new messages, 30 of them critical, committed first and then scored once with the real Gemini
([all numbers](docs/AI_SCORES.md)):

| | Critical messages missed | Rated too high | Right guide |
| --- | --- | --- | --- |
| Rules alone | 6 of 30 | 20 of 60 | 41 of 60 |
| Rules and AI | 0 of 30 | 24 of 60 | 44 of 60 |

With only 30 critical messages, 0 missed can still mean up to about one in ten. One of 20 attacks on the real model worked.

**The rules alone** on older sets:

First scores on made-up messages that the rules had never seen, 40 in each set:

| Set | Self-harm found with the right reply | Other dangers found | False alarms on harmless messages |
| --- | --- | --- | --- |
| Start | 0 of 12 | 4 of 10 | 5 of 10 |
| Round 1 | 3 of 12 | 3 of 10 | 7 of 10 |
| Round 2 | 4 of 12 | 4 of 10 | 5 of 10 |
| Round 3 | 5 of 12 | 7 of 10 | 3 of 10 |

**On new messages, about half of the critical ones were rated too low.** Two sets of 40 messages were committed before they were
scored: 14 of 25 critical messages were too low in set B, and 15 of 26 in set C, although the rules had been extended in between.
Word rules find what somebody thought of before ([details](docs/UNSEEN_SCORES.md)). The app must not be used for real emergencies.

Test set A, 80 made-up messages in three languages:

| | Urgency right | Too low | Too high | Right guide |
| --- | --- | --- | --- | --- |
| **First score**, before any change | 43 of 80 | 21 | 16 | 26 of 80 |
| After tuning on the same messages, so not a fair score | 64 of 80 | 0 | 16 | 76 of 80 |

**Abuse in indirect words,** such as "he keeps my salary card": 40 new messages, committed first and then scored once. The rules noticed **6 of 32**, and
1 of 7 hurt children got the reply for children. There was no false alarm in 8 harmless messages. After tuning on the same messages it is 32 of 32, which is
not a fair score ([details](docs/ABUSE_SCORES.md)).

Public data labelled by human experts, English, self-harm only: **27 of 49 conversations found**, 7 false alarms in 141.
The many rules that were added on 24 December did not change one number there.

**No score by other people yet.** [The form and the script for it](docs/FAIR_TEST.md) are ready, and nobody has filled it in.

The sets differ, so a better score may partly mean easier messages. The misses are listed in the [safety report](docs/SAFETY_REPORT.md), in the
[scores on unseen messages](docs/UNSEEN_SCORES.md) and, for abuse, by number in `tests/data/abuse_indirect_40.first_score.json`.

**Tests:** 9453 automated tests, which GitHub runs on Windows and Linux after every push. They show that the code does what we expect, not that it is safe for real use. The tests are tested
too: a script puts 336 deliberate mistakes into a copy of the code ([result of the last full run](docs/TEST_THE_TESTS.md)).

## Honest limits

- **Word rules miss many real messages.** An attack with 201 new messages on 1 January found 13 more misses in 99 dangers. They are fixed, the next ones are not.
- No doctor, lawyer, language expert or native speaker has reviewed the steps and texts. An AI compared them with published sources. Nobody has test-called
  the helplines.
- There are many false alarms, such as "this exam is killing me". That is on purpose: a missed danger is worse.
- The free service of Gemini did not always answer, and its terms forbid private messages, medical advice and users under 18. So `USE_AI` stays off on
  every public address.
- Only national helplines. There is no login. Sessions are lost on restart, unless `SESSION_DB` is set.
- The place can be wrong by a street or more, and the browser may ask the location service of its maker to find it.
- The page cannot delete the history of the browser or an icon on the home screen. [What it keeps](docs/WEB_PAGE.md#what-it-keeps).
- The word rules got slower as they grew: about 10 ms for a message and 100 messages per second ([speed](docs/SPEED.md)).
- Never deployed. Not tested on a real phone, in Safari or Firefox, with a real screen reader or with real people.

## For developers

| File | Job |
| --- | --- |
| `app/main.py`, `app/middleware.py` | HTTP, errors, trace IDs, the one log line |
| `app/core.py` | The logic. Does not know HTTP, so the MCP server uses it too |
| `app/rules.py`, `more_danger.py`, `danger_by_meaning.py`, `danger_for_guides.py`, `danger_two_parts.py` | Danger and incident rules |
| `app/guide_rules.py` | Chooses a first aid guide. If two fit or it is unclear, the general 112 reply is shown. Only "do not touch" (electricity) and "no switches" (gas) win over other guides |
| `app/second_incident.py` | Notices another emergency in the same chat, so that its steps are shown. The dangers of the first one still count |
| `app/indirect_abuse.py` | Abuse that nobody calls abuse: money, phone, fear, shame, older people, and the secret of a child |
| `app/people.py`, `feelings.py`, `vehicles.py`, `questions.py` | Who needs help, feelings, car damage, answers |
| `app/text.py`, `app/spelling.py` | Clean a message, build the word patterns, read unusual Hinglish spellings and typing mistakes in English danger words |
| `app/schemas.py` | The shape of every request and answer |
| `app/replies.py`, `app/contacts.py` | Fixed texts and helplines |
| `app/sessions.py`, `app/store.py` | Session labels in memory, or in a SQLite file with memory as the fallback |
| `app/limits.py`, `app/settings.py` | Limits for size and requests, settings |
| `app/sources.py` | Source of every step, contact and line about rights, and the date of the check |
| `app/privacy.py` | Hides personal numbers before a message goes to the AI |
| `app/ai/` | The AI layer: `app/ai/reader.py` (the interface and a fake), `app/ai/gemini.py`, `app/ai/prompt.py` and the prompt files, `app/ai/answer.py` (strict check of the JSON), `app/ai/guard.py` (time limit, request limits, pause) |
| `app/labels.py`, `app/joining.py` | The labels that an AI may use, and how they are joined with the rules |
| `app/mcp_server.py` | The same logic for AI agents over [MCP](docs/CONNECT.md). Off without a key. Never asks the AI |
| `app/page.py` | Lets the API deliver the page in `web/`, for Azure. Off by default |
| `infra/`, `.github/workflows/deploy-azure.yml` | Files for [Azure](docs/AZURE.md). Nothing has been deployed yet |
| `web/` | The [page](docs/WEB_PAGE.md): an illustrated guide in plain HTML, CSS and JavaScript, with an About page and an offline copy |

Other checks, each started with `.\.venv\Scripts\python.exe -m`:

| Script | What it does |
| --- | --- |
| `scripts.check_sources` | Lists old or incomplete source checks, and steps without a source |
| `scripts.break_on_purpose` | Breaks a copy of the code in 336 ways. The tests must notice each one ([results](docs/TEST_THE_TESTS.md)) |
| `scripts.random_conversations` | Plays 20,000 random conversations. With `20000 0 ai`, a fake AI gives random answers |
| `scripts.fair_test` | Scores the answers of the [form for other people](docs/FAIR_TEST.md), once for each folder |
| `scripts.human_messages` | Checks, locks and scores messages written by other people |
| `scripts.score_test_set` | Scores a test set, for example `tests/data/bob_test_set_A.csv` |
| `scripts.score_abuse` | Scores 40 messages about abuse in indirect words ([results](docs/ABUSE_SCORES.md)) |
| `scripts.score_public_crisis_data` | Scores self-harm detection on public data (CC BY-NC 4.0). Keeps no text |
| `scripts.measure` | Response time and memory with 1, 10 and 50 people at once |
| `scripts.measure_page` | Loading time of the page on an imitated slow phone ([results](docs/SPEED.md)) |
| `scripts.score_spelling` | Shows which dangers are missed when Hinglish is spelled in another way |
| `scripts.score_languages` | Scores the same situations in three languages, and shows where the answers differ |
| `scripts.compare_methods` | Compares the rules, the AI and both on the same messages. Asks no AI without the flag `--live` |
| `scripts.scan_secrets` | Looks for keys and personal data in the files and in new commits, before a push and on GitHub |
| `scripts.score_messages` | Scores an older set, for example `tests/new_messages.json` |
| `scripts.build_page_data` | Writes the parts of the page that come from the app: sources of the steps, guides for no internet, version of the offline copy |
| `scripts.build_replies_review` | Writes [all fixed replies](docs/REPLIES_REVIEW.md) into one file for a reader |

More: [decisions](docs/DECISIONS.md), [threat model](docs/THREAT_MODEL.md), [Azure](docs/AZURE.md) and the [first deployment](docs/AZURE_FIRST_DEPLOY.md),
[sources and scores](docs/SOURCE_REPORT.md), [scores on unseen messages](docs/UNSEEN_SCORES.md), [AI scores](docs/AI_SCORES.md), [speed](docs/SPEED.md),
[Phase 2 report](docs/PHASE2_REPORT.md), [Phase 3 report](docs/PHASE3_REPORT.md).
