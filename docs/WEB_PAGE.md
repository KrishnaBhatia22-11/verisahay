# The page

A page in `web/` that shows what the API answers. Plain HTML, CSS and JavaScript: no framework, no build step and nothing loaded from outside.

## Start it
Two windows, both on your own computer:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app
.\.venv\Scripts\python.exe -m http.server 5173 --bind localhost --directory web
```

Then open <http://localhost:5173>. The API must run on port 8000. Another address must be changed in two lines of `web/index.html`: the `api` line and the policy above it.

Or with one address for both: `$env:SERVE_PAGE = "1"`, start only the first command, and open <http://127.0.0.1:8000>.

## What it does
It is an illustrated guide, not a chat window: one clear answer, with large numbers like the signs at a railway station. Red is used for 112 and yellow for the number of a step and the next button.

- **In danger it shows one step at a time,** with Back, Next step, See all steps and Listen. Everything else shows all steps at once.
- **The question "Is the person awake and breathing?" is on the first screen,** with the buttons Yes and No. "No" brings the breathing steps.
- **112 is always on the screen.** It is part of the page, so it also works when the API or the internet does not.
- **It asks twice at the same time.** `/v1/triage` is the quick one: in danger it shows 112 before the steps are there. `/v1/chat` then brings the steps. If the two do not agree, the higher urgency counts.
- **Violence at home is quiet:** grey, no pictures, no sound, all steps at once. The tab is called "Home" and has a grey icon. "Hide this page", or the Escape key, clears everything, deletes the session and opens another website in place of this one, so the Back button does not return to it.
- **"Why this step?"** shows one line and the official source. The line is there only if that source gives the reason and the page was opened while it was written. Otherwise the page says that no reason was found. Our own cautions are called our own.
- **Listen** uses only a voice that is on the device. A voice that sends the text to a server is never used. Without such a voice there is no button. There is none for Hinglish.
- **Three text sizes and a dark design.** The dark design follows the device until the user changes it.
- **"Let AI help understand my message" is a choice, and it is off.** The text next to it says what is sent to Google and that it is only for made-up messages and adults. "Start again" and a reload switch it off. A small note shows when AI helped. `/v1/triage` never uses it, so 112 does not wait. The choice is shown only after `/v1/health` says that the server has an AI.
- **If something fails,** it says so, names 112 and puts the message back in the box. A message that is too long stays in the box and is not cut.
- **It always says** that this is a test version, that no doctor or lawyer reviewed it and that nobody was called.

## How a step finds its picture and its source
The API sends the text of a step and nothing else about it. `python -m scripts.build_page_data` writes `web/steps.js`: a short code made from every fixed text, with the picture, the sources and the reason. The page makes the same code and looks it up. A step without an entry is shown without a picture, so nothing breaks. A test fails if the file is out of date.

## What it keeps
The page keeps nothing. If AI is on, Google gets the message and can keep it. No cookie, no storage, no message in the address. The chat is only in the memory of the open page. It goes away with "Start again", "Hide this page", a reload or leaving the page.

## What it cannot do
- It cannot delete the history of the browser. A person who checks the phone can still see that the page was opened. The page says this in a chat about violence at home.
- It cannot hide anything from a program that watches the phone.
- The API has the names of the helplines only in English. The page has its own Hindi names. A new helpline appears in English until a name is added in `web/texts.js`. A test reminds you.
- It works at `http://localhost:5173`, not at `http://127.0.0.1:5173`, because the API allows only the first address. See `ALLOWED_ORIGINS`.

## How it was tested
- `tests/test_web_page.py` checks the files: all texts in 3 languages, 112, the policy, no storage, no outside files, labels, and the list of steps.
- `tests/test_page_in_browser.py` uses the page in a real Chrome with the real app behind it: step by step, the Yes and No buttons, the quiet mode, Hide and Back, the keyboard, a slow chat, broken answers, typed HTML and a message that is too long. It also measures 5 messages and pages × 5 screens (320 to 1440 px) × 3 text sizes × 3 languages × light and dark: nothing cut, no sideways scrolling, contrast of at least 4.5 to 1, text of at least 16 px, buttons of at least 44 px, and 112 on the screen.
- The screens were also looked at by eye, in two rounds.

This found real faults, for example long Hindi words that ran out of the page with the largest text on a small phone. They are fixed.

**Not tested:** a real phone, Safari, Firefox, a real screen reader, how the voice sounds, and real people. The Hindi and Hinglish texts were not checked by a native speaker.

## Fonts and pictures
The font is Anek (Latin and Devanagari), under the SIL Open Font License. The licence is in `web/fonts/`. The pictures were drawn for VeriSahay. No doctor checked them.
