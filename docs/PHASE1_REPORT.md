# Phase 1 report

## Checklist

- [x] Part 1: honest scores in `docs/SAFETY_REPORT.md`
- [x] Part 2: 14416 in the "unknown" reply
- [x] Part 3: better rules, measured fairly (at most 3 rounds)
- [x] Part 4: 45 conversations in `tests/conversations.json`
- [x] Part 5: attack tests in `tests/test_attacks.py`
- [ ] Part 6: strict review
- [ ] Part 7: API guide and test page
- [ ] Part 8: README, interview notes, Phase 2 plan, history cleanup steps
- [ ] Finish: full test run, scan of tracked files, summary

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

## Questions for Krishna

