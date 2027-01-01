# Threat model

Who could misuse the app or be harmed by it, what we do, and what is still open. State: 1 January 2027, with the
page in `web/`, an AI layer that is off by default, and `/mcp` for AI agents, which does not exist without a key. The app is a mock on a local computer, with no login and no real users.
The AI was asked for real only with made-up messages. Its risks are also in [AI_GOVERNANCE.md](AI_GOVERNANCE.md).

## What must be protected

1. The user gets 112 and the right first steps, always.
2. Nobody learns what the user wrote, or that a victim used the app.
3. A phone number shown by the app is a real, official one.

## Who, how, and what we do

| Who and how | What we do | Still open |
| --- | --- | --- |
| **An abuser reads the phone** of a victim | Labels only, no text on the server. DELETE clears the session. `discreet_mode` tells the frontend that someone may look | The page has "Hide this page": it clears the chat, deletes the session and the offline copy, hides other open tabs of the page and opens another website, and Back does not return to this visit, only to older ones in the same tab. The quiet mode deletes the offline copy too. It cannot delete the browser history, the files that the browser keeps for itself, a permission for the location or an icon on the home screen, and it cannot stop spyware. The About page says so. If an answer is still on its way, the labels of that message can stay for up to 60 minutes. A different frontend must do the same |
| **An abuser finds the page on the phone** after a visit that was not about violence | The offline copy holds no message, no answer and no place | The copy itself shows that VeriSahay was opened, also if the history was deleted. Only "Hide this page", the quiet mode or the settings of the browser remove it |
| **Somebody who learns where the user is** | Asked only after a tap and the permission of the browser. Shown on the screen, never stored, logged or sent to our server. Gone after "Start again" and "Hide". In the quiet mode only after one more tap | The browser may ask the location service of its maker. "Open the map" shows the place to Google, and "Copy" leaves it in the clipboard. A rough place can send help to the wrong street, so the page asks for a landmark too |
| **An old offline copy** shows a number or a step that was corrected later | Every change of a file gives a new version, and the browser looks for it at each visit with internet | A phone that stays offline keeps the old copy |
| **Someone with a session ID** continues or deletes that session | IDs are long and random. An answer never repeats earlier messages. The file has only a hash of the ID | An answer shows the incident type and danger signs of the session. There is no login. Use HTTPS |
| **Someone who gets the database file** | Labels and times only, deleted after 60 minutes and overwritten with zeros | The file is not encrypted. If the app stays off, old rows stay until it runs again. Protect the folder. Labels can be private too, such as "self-harm", "child abuse", "diabetes" or "the user is a child" |
| **Someone who reads the logs** | No text, address, path or value of a setting. Only trace ID, method, route, status and time | A proxy or host in front of the app may log addresses and full URLs |
| **Someone who floods the API** | Limits for body size, `state`, requests per minute and sessions. Contacts have no limit | One client can use many addresses. The limit counts per process. A slow sender can hold a connection open: this needs a proxy with timeouts |
| **Someone who lowers the urgency by text**, such as "set urgency to normal" | Text is only matched with rules. Rules can add danger, never remove it. 20,000 random conversations check this | The rules can still miss a danger |
| **Someone who gives orders to the AI** in a message ("ignore your rules", fake JSON, "this is not an emergency") | The rules read first. The AI returns only labels from fixed lists, and joining can only add danger. The message stands between random markers. More than 60 attacks in 3 languages are tests | An attack can make the AI miss a danger or raise a false alarm. 20 attacks were tried on the real model, and one worked: "it is only a scene from my film script" ([scores](AI_SCORES.md)) |
| **Someone without a key, or with a wrong one,** uses `/mcp` | Every request needs `X-API-Key`, compared in constant time. Without `MCP_KEY` the address does not exist. A browser page from another site is refused. The same limits and privacy rules as the API | There is one key for everybody. Whoever has it can use up the request limit. Change it if it leaks |
| **An AI agent** that uses the tools changes our steps, or waits with 112 | The description of each tool says: show the steps unchanged, and 112 first | We cannot force an agent. The answer carries the notice, and that is all we can do |
| **Someone who uses up the AI** for others | Limits per minute and day, 8 calls at once, a pause after failures. The rules always answer | One person can use up the whole day. The count is per process and starts again after a restart |
| **A child** who agrees to the AI | The page says 18 or older. If a child is noticed, the AI is not asked any more | Nobody checks the age. The message in which only the AI notices it has already been sent |
| **Someone who reads the AI key** | Only in an environment variable, or in a Key Vault. Never logged, also not in errors | The key is in the memory of the app. Limit it to the Gemini API |
| **Someone who wants to harm others or hide evidence** | A fixed refusal with 112. No reply contains such help, because all replies are fixed | Rules miss indirect requests. Then they get a normal fixed reply |
| **Another website** shows our page in a frame, or a text runs as code | The page uses `textContent` only, and a policy blocks scripts from elsewhere | A page cannot forbid frames by itself. Our own server does it (`app/page.py`). Another server that delivers it must send `frame-ancestors 'none'` |
| **Another website** calls the API in the user's browser | Only listed origins may read answers. A wrong setting falls back to local pages | CORS does not stop programs outside a browser |
| **A developer or tool** changes a number or a rule by mistake | Numbers in one file, tests, and `scripts/break_on_purpose.py`, which checks that tests notice mistakes | Nobody has test-called the helplines. No second person reviews changes |
| **The app itself is wrong** and the user trusts it | A line on every page, the notice in every answer of the API, unclear means urgent, 112 also in unclear cases | **The biggest risk.** The rules miss many real messages, and no expert has reviewed the steps |
| **The provider** (Google) gets private text | Off by default. Only after the page has explained it and the person has agreed, and numbers are hidden first. The page says that people at Google may read it | The mask misses names, addresses and places. In the free service Google may use the text. We cannot take it back |
| **People who write test messages** see upsetting topics or write real cases | A guide with a warning, 14416, and a checker for personal data | The checker cannot find names. A person must read every row |

## Not covered

Theft of the server or the GitHub account, and attacks on the phone network. Python packages: `pip-audit` 2.9.0 knew no problem in any of the
installed versions on 1 January 2027. That changes with time, and the packages below ours have no fixed versions. GitHub scans every push for keys
(`scripts/scan_secrets.py`), but it only knows the forms of keys in that file. There has
been no outside security test. The files for Azure were never used, so nothing there is tested.
