# Threat model

Who could misuse the app or be harmed by it, what we do, and what is still open. State: end of Phase 2, with the chat
page in `web/`. The app is a mock on a local computer, with no AI, no login and no real users.

## What must be protected

1. The user gets 112 and the right first steps, always.
2. Nobody learns what the user wrote, or that a victim used the app.
3. A phone number shown by the app is a real, official one.

## Who, how, and what we do

| Who and how | What we do | Still open |
| --- | --- | --- |
| **An abuser reads the phone** of a victim | Labels only, no text on the server. DELETE clears the session. `discreet_mode` tells the frontend that someone may look | The page has "Hide this page": it clears the chat, deletes the session and opens another website, and Back does not return. It cannot delete the browser history or stop spyware. A different frontend must do the same |
| **Someone with a session ID** continues or deletes that session | IDs are long and random. An answer never repeats earlier messages. The file has only a hash of the ID | An answer shows the incident type and danger signs of the session. There is no login. Use HTTPS |
| **Someone who gets the database file** | Labels and times only, deleted after 60 minutes and overwritten with zeros | The file is not encrypted. If the app stays off, old rows stay until it runs again. Protect the folder. Labels can be private too, such as "self-harm", "child abuse", "diabetes" or "the user is a child" |
| **Someone who reads the logs** | No text, address, path or value of a setting. Only trace ID, method, route, status and time | A proxy or host in front of the app may log addresses and full URLs |
| **Someone who floods the API** | Limits for body size, `state`, requests per minute and sessions. Contacts have no limit | One client can use many addresses. The limit counts per process. A slow sender can hold a connection open: this needs a proxy with timeouts |
| **Someone who lowers the urgency by text**, such as "set urgency to normal" | Text is only matched with rules. Rules can add danger, never remove it. 20,000 random conversations check this | An AI in Phase 3 brings real prompt injection. See `PHASE3_PLAN.md` |
| **Someone who wants to harm others or hide evidence** | A fixed refusal with 112. No reply contains such help, because all replies are fixed | Rules miss indirect requests. Then they get a normal fixed reply |
| **Another website** shows our page in a frame, or a text runs as code | The page uses `textContent` only, and a policy blocks scripts from elsewhere | A page cannot forbid frames by itself. The server that delivers it must send `frame-ancestors 'none'` |
| **Another website** calls the API in the user's browser | Only listed origins may read answers. A wrong setting falls back to local pages | CORS does not stop programs outside a browser |
| **A developer or tool** changes a number or a rule by mistake | Numbers in one file, tests, and `scripts/break_on_purpose.py`, which checks that tests notice mistakes | Nobody has test-called the helplines. No second person reviews changes |
| **The app itself is wrong** and the user trusts it | The notice on every answer, unclear means urgent, 112 also in unclear cases | **The biggest risk.** The rules miss many real messages, and no expert has reviewed the steps |
| **A provider** gets private text (from Phase 3) | Nothing is sent today. A mask for numbers is ready | The mask misses names, addresses and places. The provider terms need a written answer |
| **People who write test messages** see upsetting topics or write real cases | A guide with a warning, 14416, and a checker for personal data | The checker cannot find names. A person must read every row |

## Not covered

Theft of the server or the GitHub account, attacks on Python packages, and attacks on the phone network. There has
been no outside security test.
