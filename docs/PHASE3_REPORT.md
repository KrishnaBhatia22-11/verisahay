# Phase 3 report: an AI layer that only reads

24 December 2026, branch `phase-3-gemini`. **When this was written, no real AI had been asked. The first real scores came on 1 January 2027: [AI_SCORES.md](AI_SCORES.md).**

## What was built

| Part | In short |
| --- | --- |
| AI layer | `app/ai/`: one interface, fakes for tests, Gemini behind it. It returns labels from fixed lists. The rules read first, the join can only add danger |
| Contract 1.1 | `allow_ai` in the request, `ai_used` in the chat reply, `ai_available` in health. Clients for 1.0 work without a change |
| Prompt and governance | A versioned prompt file, attack messages in 3 languages, [AI_GOVERNANCE.md](AI_GOVERNANCE.md) with the terms and the OWASP list of 2026 |
| Failure tests | Fakes that lie, obey the user, hang, fail or send nonsense. The urgency is never lower than with the rules alone |
| Evaluation tool | `scripts/compare_methods.py`: rules, AI and both on the same messages, with McNemar's test. It can stop and go on. It needs `--live` |
| Page | A choice that is off, in 3 languages, and a small note when AI helped |
| Azure | [Files only](AZURE.md): Bicep, and a workflow that starts by hand |

## How good is the AI?

**Not measured in Phase 3.** All readers in the tests are fakes. They show that a bad answer does no harm to the urgency. They say nothing
about how many dangers Gemini finds.

The rules alone on the new practice set (90 messages, written by an AI, for tuning only): 38 at the right level, 26 critical
messages rated too low, 18 of 18 harmless messages rated too high. This shows why a second reader could help. It is not a
fair test, because the messages were written to be hard for word rules.

## Results

| Check | Result |
| --- | --- |
| All tests | 8874 passed, 0 failed |
| Random conversations, rules only | 20,000, no problem |
| Random conversations with a fake AI that answers at random | 20,000, no problem. The urgency was never lower than with the rules alone |
| Deliberate mistakes | 292 of 292 noticed. After the last changes, those in the changed files were run again |
| 6,509 messages, old code against new code with the AI off | The same urgency, signs, guide and contacts |
| Page in Chrome, with a fake AI | 261 checks, no problem left |

## Faults that we found in our own work

| Fault | What we did |
| --- | --- |
| A phone number with a control character between two digits was not hidden, and the character was removed later. The whole number would have gone to Google | The mask removes such characters first. Test and deliberate mistake added |
| The findings of the AI were lost with the next message | They are kept apart in the session |
| Discreet mode could end after a later message | Once on, it stays on |
| The reply to "is this chat private?" was not true with the AI on | A second fixed text that names Google |
| Without a setting, a log in our Google project could keep the requests | `store: false` is sent with every request |
| A short reply such as "aaj" in a Hinglish chat was answered in English | The chat keeps its language until a message clearly shows another one |
| The page showed the AI choice although the server had no AI | It appears only after `/v1/health` says `ai_available: true` |
| The time limit of the package counts parts of a call, not the whole call | Our own clock around it |

## Old tests that were changed

| Test | Change | Why |
| --- | --- | --- |
| `test_health.py` | Version 1.1 and `ai_available` | Contract 1.1 |
| `test_long_conversations.py`, `conversations.json` | "ok", "hmm" and "shayad" in a Hinglish chat now expect Hinglish, not English. Reply and urgency are the same | A short reply keeps the language of the chat |
| `test_schemas.py` | The two new fields | Contract 1.1 |
| `test_workflow.py` | Skips `deploy-azure.yml` | That file must sign in to Azure. It has its own strict tests in `test_azure.py` |
| `conftest.py` | Removes AI settings before the tests | A key on the computer must never be used by a test |

No test was deleted or skipped. No urgency went down and no frozen score changed.

## After Phase 3: two changes before the first live run

- An answer of the AI with an unknown label has its own code, `unknown_label`. The report of a live run shows this count and
  the count of `bad_answer`. `results/` is ignored by Git.
- A second emergency in the same chat gets its own steps (`app/second_incident.py`). The reasons are in `DECISIONS.md`.

## What is not tested

- **The real Gemini** was not tested in Phase 3. See [AI_SCORES.md](AI_SCORES.md) for what came later.
- **Azure:** the Bicep file was checked with Bicep CLI 0.50.24 (lint and build, no errors), but it was never deployed.
- The Hindi and Hinglish texts were not read by a native speaker. No real phone, no Safari or Firefox, no screen reader.
- No doctor or lawyer has checked anything. Nobody has called the helplines.

## Before the first real call (state of Phase 3; points 2, 4 and 5 are done)

1. Read the terms again, and the new policy of 5 January 2027.
2. Make a key that is limited to the Gemini API, and put it only into an environment variable.
3. Look up the free limits in AI Studio, and set `AI_PER_MINUTE` and `AI_PER_DAY` lower.
4. Send 3 made-up messages first. Check that Google accepts the request, the time taken and the log line. The public
   description of the API lists every field that we send, but the header `X-Server-Timeout` is a guess.
5. Then the practice set with `--live`. Never tune on the sets B and C.
6. For a fair score: new messages by other people, locked before anybody sees a result.

**If rules and AI together do not miss clearly fewer dangers than the rules alone, the AI stays off.**
