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

- **112, 108 and 1098 are always on the screen,** on both pages and in every state: loading, error, no internet, quiet mode, and without JavaScript. They are fixed in the HTML. A tap opens the dialler of the phone. Nothing is called by itself. With a mouse the page says "Dial the number on a phone".
- **Six choices show their steps at once,** without asking the server: road accident, medical emergency, attack or threat, not safe at home, online fraud, and thoughts of hurting myself. Under "Medical emergency" there are 13 closer choices, such as chest pain or snakebite. What a person writes after a choice can raise the urgency, but never lower it in that chat.
- **A message asks the server twice at the same time.** `/v1/triage` is the quick one: in danger it shows 112 before the steps are there. `/v1/chat` then brings the steps. If the two do not agree, the higher urgency counts.
- **In danger it shows one step at a time,** with Back, Next step, See all steps and Listen. Everything else shows all steps at once.
- **The question "Is the person awake and breathing?"** has the buttons Yes and No. "No" brings the breathing steps.
- **Where am I?** Only after a tap and the permission of the browser: coordinates, how exact they are, the time, a button to copy and a link to a map. If they are rough (more than 100 m) or the browser refuses, the page says what else to tell 112.
- **Violence at home is quiet:** grey, no pictures, no sound, all steps at once. The tab is called "Home" and has a grey icon. The offline copy is deleted, and the place is asked for only after one more tap. "Hide this page", or the Escape key, clears everything, deletes the session and the offline copy, and opens another website in place of this one, so the Back button does not return to this visit. Older visits in the same tab can still be found. Other open tabs of the page hide too. If the internet is so slow that the answer is still on its way after a third of a second, the labels of that one message stay on the server for up to 60 minutes.
- **"Why this step?"** shows one line and the official source. The line is there only if that source gives the reason and the page was opened while it was written. Otherwise the page says that no reason was found. Our own cautions are called our own.
- **Listen** uses only a voice that is on the device. A voice that sends the text to a server is never used. Without such a voice there is no button. There is none for Hinglish.
- **Three text sizes and a dark design.** The dark design follows the device until the user changes it.
- **AI is off.** "Use AI to understand my message" first explains what is sent to Google and then asks. "Start again", a reload and "Turn AI off" end it. `/v1/triage` never uses it, so 112 does not wait. The button is shown only after `/v1/health` says that the server has an AI.
- **If something fails,** it says so, names 112, shows the choices and puts the message back in the box. A message that is too long stays in the box and is not cut.
- **One line on each page:** "First steps from published sources. Not reviewed by a doctor. In danger, call 112." All limits, test results, sources and the rules about data are on the About page (`web/about.html`).

## Without internet
After one visit the browser keeps the files of the page (`web/sw.js`), and the page can be installed from the menu of the browser. Steps, pictures and helplines then open without internet. The word rules run on the server, so without internet a message is not judged: the page names 112 and shows the choices. The copy holds a fixed list of files, never a message, an answer or a place. The Hindi font is kept after it was used once.

This needs HTTPS, or `127.0.0.1` / `localhost` on your own computer.

## How a step finds its picture and its source
The API sends the text of a step and nothing else about it. `python -m scripts.build_page_data` writes `web/steps.js`: a short code made from every fixed text, with the picture, the sources and the reason. The page makes the same code and looks it up. A step without an entry is shown without a picture, so nothing breaks. The same command writes `web/guides.js` (the fixed guides, made by the functions of the API) and the version in `web/sw.js`. So run it after every change in `web/`. Tests fail if a file is out of date.

## What it keeps
The page keeps no message and no place. The browser keeps the offline copy of the files. If AI is on, Google gets the message and can keep it. No cookie, no storage, no message in the address. The chat is only in the memory of the open page. It goes away with "Start again", "Hide this page", a reload or leaving the page.

## What it cannot do
- It cannot delete the history of the browser, the files that the browser keeps for itself, a permission for the location, or an icon on the home screen. A person who checks the phone can still see that the page was opened. The page says this in a chat about violence at home.
- It cannot hide anything from a program that watches the phone.
- The API has the names of the helplines only in English. The page has its own Hindi names. A new helpline appears in English until a name is added in `web/texts.js`. A test reminds you.
- It works at `http://localhost:5173`, not at `http://127.0.0.1:5173`, because the API allows only the first address. See `ALLOWED_ORIGINS`.

## How it was tested
- `tests/test_web_page.py` checks the files: all texts in 3 languages, every number, the measured results on the About page, the policy, no storage, no outside files, labels, that every choice means the same to the page and the API, and that the generated files are up to date.
- `tests/test_page_in_browser.py` uses the page in a real Chrome with the real app behind it: the steps, the choices, the quiet mode, Hide and Back, the keyboard, a slow chat, broken answers, no internet, the place (allowed, rough, refused, late), the agreement about the AI, and what the offline copy holds. It also measures 11 pages and states × 6 screens (320 to 1440 px) × 3 text sizes × 3 languages × light and dark: nothing cut, no sideways scrolling, contrast of at least 4.5 to 1, text of at least 16 px, buttons of at least 44 px, and 112 on the screen.
- On 1 January 2027, screenshots of 9 pages and states at 360, 390, 768 and 1440 px, light and dark, English and Hindi, were made, and a part of them was looked at by an AI, in two rounds. It found a gap in the desktop page, an About page in two broken columns, and language buttons on the About page that did nothing.
- The order of the Tab key and the names for a screen reader were read in Chrome. Loading times: [SPEED.md](SPEED.md).

A hostile review by a second AI on the same day found six serious faults, for example that details after a choice could lower the urgency, and that Back could find the page after "Hide this page". They are fixed, and each has a test. Its second round found two serious faults in those repairs: a victim of violence at home could get the steps for an attack by a stranger, and a late answer could delete a chat that was still in use. They are fixed too. Nobody has reviewed that last repair.

This found real faults, for example long Hindi words that ran out of the page with the largest text on a small phone. They are fixed.

**Not tested:** a real phone, Safari, Firefox, a real screen reader, how the voice sounds, and real people. The Hindi and Hinglish texts were not checked by a native speaker.

## Fonts and pictures
The font is Anek (Latin and Devanagari), under the SIL Open Font License. The licence is in `web/fonts/`. The pictures were drawn for VeriSahay. No doctor checked them.
