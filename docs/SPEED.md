# Speed and memory

## Now (1 January 2027)

`python -m scripts.measure`, same computer as below. **The word rules got more than twice as slow in a week,** because many rules were added after each test.

| What | Middle | 95% under |
| --- | --- | --- |
| Normal message | 10.6 ms | 11.4 ms |
| 2000 characters | 156 ms | 163 ms |
| 10 people at once | 99 ms | 117 ms |
| 50 people at once | 494 ms | 530 ms |

About 100 requests per second. Memory: 61 MB after 17,500 requests, and nearly level at the end. It is still quick for one person, but one process could not serve a
city. Speed was not improved here, because a faster rule that misses a danger would be worse.

## 24 December 2026

One server process on the computer of the developer, Windows 11, measured with `python -m scripts.measure`. Another computer gives other numbers.

| What | Before, middle / 95% under | 24 December, middle / 95% under | 24 December with SQLite |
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

## The page (1 January 2027)

`python -m scripts.measure_page http://127.0.0.1:8000`, middle of 5 rounds, in the Chrome of the same computer. Chrome slowed itself down to 1.6 Mbit/s
with 150 ms of delay and a processor that is 4 times slower. **This is an imitation, not a real phone.** The server was on the same computer.

| | English | Hindi |
| --- | --- | --- |
| First visit: first text on the screen | 0.9 s | 1.0 s |
| First visit: everything loaded | 1.3 s | 2.8 s |
| Size of the first visit | 107 KB | 359 KB |
| Second visit, from the offline copy: first text | 0.2 s | 0.2 s |
| From a tap on a choice to its steps | 0.1 s | 0.2 s |

- Hindi needs a second font of 258 KB. The text is readable before it arrives, in the font of the phone.
- After the first visit, the offline copy is loaded in the background: all files and pictures. That traffic is not in the table.
