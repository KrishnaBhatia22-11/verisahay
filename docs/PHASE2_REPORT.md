# Phase 2 report

Branch `phase-2`. Phase 3 is not started: no AI and no Groq calls. No new dependencies.

## Checklist

- [x] Part 0: finish Phase 1 on `main` and push it
- [x] Part 1: privacy mask (`app/privacy.py`, 256 tests). Not connected to anything yet: no text leaves the server
- [x] Part 2: source gate (`app/sources.py`, `python -m scripts.check_sources`)
- [x] Part 3: incident record (`app/store.py`, setting `SESSION_DB`, default is memory)
- [x] Part 4: limits (`app/limits.py`)
- [x] Part 5: works when things break (`tests/test_failures.py` breaks every function of the logic once)
- [x] Part 6: test the tests (`python -m scripts.break_on_purpose`)
- [x] Part 7: random conversations: 20,000 played, 0 problems
- [x] Part 8: fair testing by real people (guide, template, `python -m scripts.human_messages`), tested with fake rows only
- [x] Part 9: measure and clean (`python -m scripts.measure`)
- [x] Part 10: second full review: 101 new cases read by hand, changed code broken again on purpose
- [x] Part 11: documents
- [x] Finish: full tests (3177 passed, 3200 after the answers below), scan of all tracked files, push of the branch

## Decisions made alone

- Part 2: with `REQUIRE_REVIEW=1`, every incident reply becomes the existing 112 sentence and the 112 steps of the
  "unknown" reply. The contacts stay, so fraud still shows 1930 first and a sad message still shows 14416 first.
  The two refusals stay, because they contain no guidance. An unclear value of the setting counts as on.
- Part 2: contacts have no approver yet, so the report lists them as "no reviewer".

- Part 3: while the database does not work, a copy in memory is used and the file is tried again after 30 seconds.
  Changes made in between are then written, and danger signs of both sides are joined, so none is lost.
- Part 3: a damaged database file is never deleted by the app. Only the log says `store=memory`. Someone must look.
- Part 3: with several server processes and a locked file, one process may not know a danger that another one saw
  in those 30 seconds. With one process this cannot happen.

- Part 4: `GET /v1/contacts` and `/v1/health` have no limit, so a limited user can always load the helplines. DELETE
  has its own limit, so clearing a session works even when chat is limited.
- Part 4: the limit uses the address of the connection and ignores `X-Forwarded-For`, because anyone can write that
  header. Behind a proxy, all users look like one client unless uvicorn trusts that proxy (`--forwarded-allow-ips`).
  By default uvicorn trusts only a proxy on the same computer.
- Part 4, old test changed: a session ID of 100,000 characters is now refused with 413 and the 112 sentence. Before,
  it got a normal answer. An ID of 30,000 characters still does.

- Part 6: 131 deliberate mistakes, all caught after 9 missing tests were added. See `TEST_THE_TESTS.md`.
- Part 9: `MAX_SESSIONS` is now 10,000 by default. With 1,000, one client could push out the sessions of all others.
- Part 10: you said no more rounds of word rules. I fixed only wrong replies and whole missing meanings, and listed the
  dangers that are still missed in `SAFETY_REPORT.md`.
- Part 10: "stranger" was critical by accident. Krishna then decided: alone it is urgent, never normal.

## Measurements (this computer, one server process)

| What | Memory store | SQLite |
| --- | --- | --- |
| Normal message, middle / 95% under | 2.3 / 2.8 ms | 4.6 / 5.3 ms |
| 2000 characters, middle / 95% under | 22 / 24 ms | 24 / 26 ms |
| 50 clients at once, middle / 95% under | 100 / 118 ms | 179 / 194 ms |
| Requests per second with 50 clients | 485 | 276 |
| Memory before / after 10,000 requests | 45 / 52 MB | 48 / 54 MB |

After 20,000 requests memory was still 52 MB, so the growth is the session store and not a leak.

## New allowed values

- Error status 413 with `code` `too_large`. The message for 429 now also says to call 112 in an emergency.

- The error for a `message` over 2000 characters also names 112. The text is not repeated.

## Answered by Krishna

- `CLAUDE.md` now names Phase 1 and 2 as built. There is no AI until Krishna approves Phase 3.
- "Strange" or "stranger" alone is urgent.
- The error for a message over 2000 characters names 112.
- Urgency never goes down when the user later denies a danger.
- Paid use of an AI service is not allowed.

## Still open

- Who reviews the guides, writes test messages and test-calls the helplines, and when?
- Before Phase 3: who asks Groq in writing about the terms?
