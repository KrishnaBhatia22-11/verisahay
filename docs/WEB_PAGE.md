# The chat page

A small page in `web/` that shows what the API answers. Plain HTML, CSS and JavaScript: no framework, no build step and nothing loaded from outside.

## Start it
Two windows, both on your own computer:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app
.\.venv\Scripts\python.exe -m http.server 5173 --bind localhost --directory web
```

Then open <http://localhost:5173>. The API must run on port 8000. Another address must be changed in two lines of `web/index.html`: the `api` line and the policy above it.

Or with one address for both: `$env:SERVE_PAGE = "1"`, start only the first command, and open <http://127.0.0.1:8000>.

## What it does
- **"Let AI help understand my message" is a choice, and it is off.** The text next to it says what is sent to Google and that it is only for made-up messages and adults. "Start again" and a reload switch it off. A small note shows when AI helped. `/v1/triage` never uses it, so 112 does not wait. The choice is shown only after `/v1/health` says that the server has an AI. Until then, and if that request fails, it is hidden and nothing is sent to an AI. The rest of the page does not wait.
- **112 is always on the screen.** It is part of the page, so it also works when the API or the internet does not.
- **It asks twice at the same time.** `/v1/triage` is the quick one: in danger it shows 112 before the steps are there. `/v1/chat` then brings the steps. If the two do not agree, the higher urgency counts.
- **In danger it is plain and still:** white, no Bob, no animation. The page jumps to the answer and does not glide.
- **Violence at home:** the tab is called "Home" and has a grey icon. "Hide this page", or the Escape key, clears everything, deletes the session and opens another website in place of this one, so the Back button does not return to it.
- **If something fails,** it says so, names 112 and puts the message back in the box.
- **It always says** that this is a test version, that no doctor or lawyer reviewed it and that nobody was called.

## What it keeps
The page keeps nothing. If AI is on, Google gets the message and can keep it. No cookie, no storage, no message in the address. The chat is only in the memory of the open page. It goes away with "Start again", "Hide this page", a reload or leaving the page.

## What it cannot do
- It cannot delete the history of the browser. A person who checks the phone can still see that the page was opened. The page says this in a chat about violence at home.
- It cannot hide anything from a program that watches the phone.
- The API has the names of the helplines only in English. The page has its own Hindi names. A new helpline appears in English until a name is added in `web/texts.js`. A test reminds you.
- It works at `http://localhost:5173`, not at `http://127.0.0.1:5173`, because the API allows only the first address. See `ALLOWED_ORIGINS`.

## How it was tested
`tests/test_web_page.py` checks the files: all texts in 3 languages, 112, the policy, no storage, no outside files, labels.

The page itself was tested in Chrome without a window, on Windows:
- 6 screens: 320 × 568, 390 × 844, 768 × 1024, 1366 × 768 and two phones sideways, in 3 languages: 326 states of the page. Each was checked for cut or split text, contrast of at least 4.5 to 1, text of at least 16 px, buttons of at least 44 px and 112 on the screen. Also with text at 200 %, with the keyboard only and with the names that a screen reader gets.
- 70 checks with no internet, a slow or hanging API, errors, strange answers, typed HTML, "Hide this page", Back and reload.

- 144 checks of the hidden AI choice: health says no, fails, hangs, is slow or gives a strange answer.
- 117 checks of the AI choice with a fake AI that answers after 3 seconds, hangs, or finds a danger: phone, small phone and laptop, 3 languages, with the Tab and Space keys.

This found real faults, for example a helpline number that broke into two lines ("10 / 2"). They are fixed.

**Not tested:** a real phone, Safari, Firefox, a real screen reader, and real people. The Hindi and Hinglish texts were not checked by a native speaker.

## Fonts and pictures
Baloo 2 and Bangers are under the SIL Open Font License. Their licences are in `web/fonts/`. The pictures were drawn for VeriSahay.
