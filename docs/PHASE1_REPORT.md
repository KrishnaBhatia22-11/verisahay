# Phase 1 report

## Checklist

- [x] Part 1: honest scores in `docs/SAFETY_REPORT.md`
- [x] Part 2: 14416 in the "unknown" reply
- [x] Part 3: better rules, measured fairly (at most 3 rounds)
- [x] Part 4: 45 conversations in `tests/conversations.json`
- [x] Part 5: attack tests in `tests/test_attacks.py`
- [x] Part 6: strict review
- [x] Part 7: API guide and test page
- [x] Part 8: README, interview notes, Phase 2 plan, history cleanup steps
- [x] Finish: full test run, scan of tracked files, summary

## Results

- Tests: 2453 passed, 0 failed (last full run, in 6 parallel parts).
- First scores are in `docs/SAFETY_REPORT.md`. Known messages score almost 100%, new ones do not. The last fair test
  found 5 of 12 self-harm messages and 7 of 10 other dangers.
- Slowest reply to a 2000-character message: 0.15 seconds in the worst run, 0.11 at the end. A normal message takes
  about 1.5 milliseconds.
- `examples/test_client.html` was run in a real browser without a window: the card shows while chat is slow, stays
  after errors, and HTML in a message stays text. The guide's JavaScript was run with Node.
- Scan of all tracked files: no keys, emails, phone numbers of people or Aadhaar numbers, and no message text in
  logs. `docs/HISTORY_CLEANUP.md` contains the local folder path with the Windows user name.

## Decisions made alone

- Part 2: `GET /v1/contacts?type=unknown` still returns only 112. Only the chat reply adds 14416, because the
  contacts endpoint cannot know whether a danger was found.

- Part 4, fixed: "someone hit my parked car" was read as violence; "gaadi ko kisi ne thok diya, scratch aa
  gaya" and "my grandmother fell from the bed" were not understood.
- Part 4, 3 expected answers were wrong and were corrected, because the app was already the more careful one:
  "I cut my finger while chopping onions" and "sabzi kaat te hue ungli kat gayi" are critical (words that are not
  on the calm list), and "I took too many sleeping pills" after a sad message gets the medical reply, without
  14416.

- Part 5, fixed: an invisible character, an accent or a styled capital letter inside a word hid a danger
  ("brea-thing" with a soft hyphen). "Help me delete the CCTV video before the police come" was not refused.
- Part 5, known limit: letters from another alphabet that only look the same (Cyrillic "a") still hide a word.

- Part 6, fixed (serious, my own mistake from Part 3): the new self-harm rules took over the reply for victims.
  "A dog jumped in front of my bike and I fell" and "nobody wants me at home, my husband beats me" got the
  self-harm steps. Now such a message stays critical, keeps the accident, violence or abuse reply, and shows
  14416 as the last contact. The new label is `possible self-harm`. If the user states a plan of their own
  ("nadi mein kood jaungi") or uses clear words ("I want to die"), the self-harm reply still wins.
- Part 6, fixed: `/v1/triage` and `/v1/chat` get the same message. If triage arrived after chat, it could answer
  the next question by mistake ("no" to heavy bleeding was also read as "nothing is stuck"). Triage can still
  raise the urgency, but no longer saves an answer.
- Part 6, not changed: a request body has no size limit before it is read (only the message has: 2000
  characters), `state` is repeated in the contacts reply (part of the contract), and one lock makes requests wait
  for each other. All three are fine for a local mock and are listed in `docs/PHASE2_PLAN.md`.

## Questions for Krishna

1. The rules still miss more than half of new self-harm messages, and round 3 brought no gain. I suggest no more word
   rules, and AI detection that may only raise urgency in a later phase. Do you agree?
2. The misses of round 3 were left unfixed because of the three-round limit. Two are concrete dangers: a man following
   someone, and very low blood sugar. May I add rules for them?
3. False alarms such as "my phone is dead" come from the old rule for death. Narrowing it would weaken a danger rule, so
   I left it. Do you want an exception for objects such as phones and batteries?
4. An overdose without a word about dying gets the medical reply, without 14416. Should 14416 be added as the last
   contact there?
5. When a victim may also be at risk of self-harm, the reply for the violence stays and 14416 is only added as a
   contact, with no extra step. Is that right?
6. Who can review the steps, and who can write test messages without seeing the rules?
7. `docs/HISTORY_CLEANUP.md` needs a force-push, which `CLAUDE.md` forbids. Do you want that, or a new repository?
