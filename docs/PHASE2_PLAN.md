# Phase 2 plan (plan only, nothing is built)

Phase 2 in `docs/PART1_CONTEXT.md` is the "safe base": rules, contacts, masking, fixed steps and an incident record
that work with Groq off. The AI layers come in phases 3 and 4. Everything here is **Proposed** until Krishna approves.

## Order of work

| Step | Work | Done when |
| --- | --- | --- |
| 1 | **Reviews.** A doctor or nurse checks the medical steps, a legal aid expert checks the violence and fraud steps, and Hindi and Hinglish speakers check the language. Test-call the helplines where that is allowed | Every reply has a named reviewer and a date |
| 2 | **Independent test messages.** People who did not see the rules write made-up messages, at least 30 per group and language | The set is locked before anyone scores it |
| 3 | **Source gate.** Each guide and contact has an approver, a check date and a maximum age. The 112 card never switches off | An expired guide is not shown, and a test proves it |
| 4 | **Privacy mask.** Hide phone, email, UPI, card, PAN and Aadhaar patterns before any text could leave the server | Tests with made-up values pass. It does not catch names or addresses |
| 5 | **Incident record in a database.** Labels only, with an end date and a delete function | A restart keeps sessions, and no message text is in the database |
| 6 | **Limits.** Rate limit, a size limit for the request body, a length limit for `state` | Tests for each limit pass |
| 7 | **Guides that are missing**, see `docs/GUIDES_NEEDED.md` | Each has an official source and a reviewer |

## For later phases: AI on top of the rules

- The rules keep running first on the original message. AI may only **raise** the urgency.
- First goal: recognise self-harm and danger that the rules miss. Measure on the independent set.
- If the AI fails, is slow or gives an unusable answer, the fixed steps are used and `fallback_used` is true.
- Critical and self-harm cases keep fixed, reviewed text.
- Provider terms: use made-up messages only. Ask Groq in writing before any real user (section 20 of the context).

## Decisions needed first

1. Which database, and where is it hosted? PostgreSQL on Azure is proposed.
2. How long may labels be kept?
3. Who are the reviewers?
4. What result is good enough to continue? Suggestion: agree on the highest accepted share of missed dangers
   **before** scoring.
5. New dependencies (database driver, rate limiting) need approval.

## Risks

- Reviewers may not be found in time. Then the app stays a mock.
- More rules can break correct replies, as in Part 6 of `docs/PHASE1_REPORT.md`. Test victims' messages every time.
- False alarms are high. Measure them in every round.
