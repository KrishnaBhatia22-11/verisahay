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
- [ ] Part 11: documents
- [ ] Finish: full tests, scan, push the branch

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

## New allowed values

- Error status 413 with `code` `too_large`. The message for 429 now also says to call 112 in an emergency.

## Questions for Krishna

- `CLAUDE.md` still says "Phase 1 only" and "no database". I did not change your rules file. Should the line say Phase 2?
