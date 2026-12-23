# Speed and memory (24 December 2026)

One server process on the computer of the developer, Windows 11, measured with `python -m scripts.measure`. Another computer gives other numbers.

| What | Before, middle / 95% under | Now, middle / 95% under | Now with SQLite |
| --- | --- | --- | --- |
| Normal message | 4.4 / 5.0 ms | 4.0 / 4.4 ms | 7.3 / 9.7 ms |
| 2000 characters | 58 / 60 ms | 49 / 52 ms | 53 / 55 ms |
| 1 person at once | 4.1 / 4.5 ms | 3.8 / 4.2 ms | 6.9 / 7.9 ms |
| 10 people at once | 38 / 43 ms | 36 / 39 ms | 64 / 67 ms |
| 50 people at once | 194 / 200 ms | 175 / 189 ms | 314 / 339 ms |
| Requests per second, 50 at once | 255 | 278 | 158 |

Memory: 47 MB after 3,500 requests and 53 MB after 14,000 more. It stays level when the session store is full, so nothing leaks. (This run
had other programs beside it, which does not change memory.)

- **The slowest part is the word rules:** several hundred patterns, read again for each spelling of the message. In Phase 2 a normal message took
  2.3 ms. The guides, the two-part rules and the spelling layer made it slower.
- **Fixed:** plain English letters skip the slow Unicode step, equal versions of a message are read once, and the pattern lists are built once.
  In the logic alone, without HTTP, the average fell from 2.7 to 1.75 ms. 4,682 texts got exactly the same answers before and after.
- **Not done on purpose:** a cache for messages. It would keep message text in memory, and this project never stores it.
- 50 people at once wait in line, because one process uses one processor core.
