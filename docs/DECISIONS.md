# Decisions

Each line: what we chose, what we did not choose, and why.

| Decision | Rejected option | Why |
| --- | --- | --- |
| Rules can only raise urgency | Lower it again when the user says "all fine" | A person may be forced to write that, or be wrong. Cost: a session stays critical for up to 60 minutes |
| Unclear counts as urgent | Ask first, then decide | Questions cost time in an emergency |
| Stop writing word rules after three rounds | A fourth round | Round 3 brought no gain on new messages |
| Fixed replies | Text written by an AI | Every sentence can be reviewed, and nothing can be invented |
| Phone numbers in one file | Numbers inside the replies only | One place to check, with source and date |
| Logic without FastAPI | Everything in the HTTP file | An MCP server can use the same logic later |
| Store labels, never text | Store the chat to improve the app | A leak of such texts could put a victim in danger |
| Memory by default, SQLite if wanted | A database by default, or PostgreSQL now | No setup, no file on disk that must be protected. SQLite is part of Python |
| Work from memory while the database fails | Return an error | Help must not depend on a database |
| Never delete a damaged database file | Make a new one automatically | A person should decide about lost data |
| Store a hash of the session ID | Store the ID | Someone with the file cannot continue a session |
| A wrong setting uses a safe value and is logged by name | Stop at the start, or log the value | The app must run, and the value could be a key |
| An unclear `REQUIRE_REVIEW` counts as on | Counts as off | On is the strict choice |
| An old contact stays visible | Hide it | A number that is probably right is better than none. 112 can never be hidden |
| Contacts without a request limit | One limit for everything | A limited user must still find a helpline |
| Limit by connection address | Trust `X-Forwarded-For` | Anyone can write that header |
| 10,000 sessions | 1,000 | With 1,000, one client could push out the sessions of others in about 8 minutes |
| "Strange" or "stranger" alone is urgent, never normal | Keep it critical, because "strang" also finds "strangled" | Krishna decided. Real strangling and any other danger in the message stay critical |
| The error for a too long message names 112 | Only name the wrong field | A long message can be about an emergency. The text itself is never repeated |
| Hide too many numbers in the mask | Only hide exact formats | A hidden amount is a small loss, a leaked phone number is not |
| A test set is scored once and then kept | Improve the rules and score again | A second score on known messages looks better than the truth |
| Break the code on purpose with our own script | A tool such as mutmut | No new dependency, and we choose the mistakes that matter for safety |
| A source check by an AI, with a label on every answer | Wait for a doctor and a lawyer | Krishna decided. It is weaker than a review, so the label says it in every language |
| A guide only when exactly one fits | Show the most likely one | A wrong guide can harm. The general reply always starts with 112 |
| With a gas leak, 112 is in step 4 | 112 in step 1, as in other critical cases | Using a phone inside a room full of gas is dangerous. First go out. 112 stays the first contact. Krishna agreed |
| The user as the patient gets the guide with "you" | Only the general reply, or "the person" | The steps matter, and the words must fit. Guides that need a helper, such as choking, are not shown |
| Poisoning guide only for a child or a clear accident | For every poisoning | An adult may have done it on purpose. Then the general reply also shows 14416 |
| Low sugar guide only when diabetes is mentioned | For every "low sugar" | Sugar is wrong in many other cases |
| Rights after the steps, with a label | A new field in the API | The contract stays the same. Emergency steps come first |
| The 2027 fraud rule only when the date is clear | Show it to everyone from 2027 | It does not apply to older fraud |
| Wash an animal bite for at least 15 minutes | 10 minutes as in the ASHA manual | WHO says 15. Rabies is nearly always deadly |
| Injector first, 112 in the same step | 112 first | The source says to use it at once. The step also names 112, so nobody waits with the call |
| An old injury with a guide stays urgent | "Normal", as for other old incidents | A bite can cause rabies weeks later |
| Correct typing mistakes only in a short list of English danger words | A spell checker for all words | It can only add a danger. Real words next to one, such as "heard" and "threat", are never changed |
| A page without a framework | React or similar | One form and one list. No build step, and nothing is loaded from outside |
| The page asks triage and chat at the same time | Only chat | 112 is on the screen even if chat is slow or fails |
| The page tells the user that a message is too long | Cut it at 2000 characters | The danger could be in the part that is cut off |
| "Hide this page" replaces the page | Open a new tab | With a new tab, the chat would still be behind it |
| High sugar, or insulin that was not taken, switches off the guide that gives sugar | Read "diabetic and confused" as low sugar every time | The NHS page on high blood sugar calls confusion or drowsiness with high sugar an emergency. The general 112 reply says no food |
