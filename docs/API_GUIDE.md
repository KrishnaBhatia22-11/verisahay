# API guide (version 1.1)

For the person who builds the frontend. This is a **mock**: the replies are fixed, an AI helps only if the server and the user allow it, and the steps
are **written from published sources and not reviewed by a doctor or lawyer**. Use made-up messages only. The examples on this page are checked by
`tests/test_api_guide.py`.

## New in 1.1

Three additions. A client written for 1.0 works without a change.

- Request: `allow_ai`, optional, `false` if it is missing. Triage takes it too and ignores it.
- Chat reply: `ai_used`, true or false.
- Health: `ai_available`, true or false.

The AI is Gemini, and it is off on the server by default. How much it helps, on made-up messages: [AI_SCORES.md](AI_SCORES.md).

## Run it

Windows PowerShell, in the project folder, with Python 3.12:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

- The API is at `http://127.0.0.1:8000`. An interactive page is at `http://127.0.0.1:8000/docs`.
- The browser may call it only from `http://localhost:3000` or `http://localhost:5173`. For another address, set
  `$env:ALLOWED_ORIGINS = "http://localhost:4000"` before you start it. Separate several with commas.
- Test page: start the API, then in a second window run
  `.\.venv\Scripts\python.exe -m http.server 5173 --bind localhost --directory examples` and open
  `http://localhost:5173/test_client.html`. Opening the file directly does not work, because the browser blocks it.

## Settings

Environment variables, all optional. A wrong value never stops the app: the default is used, and the log shows the name
of the setting.

| Setting | Default | Meaning |
| --- | --- | --- |
| `ALLOWED_ORIGINS` | the two local addresses above | Web pages that may call the API |
| `REQUIRE_REVIEW` | `0` | `1` shows a guide only while its source check is complete and at most 180 days old. Otherwise the 112 reply is shown. The check is done by an AI, not by a doctor or lawyer |
| `SESSION_DB` | empty | Path of a SQLite file for the session labels. Empty: memory only, lost on restart |
| `MAX_SESSIONS` | `10000` | When it is full, the oldest session goes |
| `MAX_BODY_BYTES` | `32768` | Larger requests get 413 |
| `MAX_STATE_LENGTH` | `100` | Characters in `state` |
| `REQUESTS_PER_MINUTE` | `120` | For each client address. One message is two requests, triage and chat |
| `SERVE_PAGE` | `0` | `1`: the API also delivers the page in `web/`, so both have one address. Then `/docs` is still there |
| `MCP_KEY` | empty | Opens `/mcp` for AI agents with this key, see [CONNECT.md](CONNECT.md). Empty or too short: `/mcp` does not exist |
| `USE_AI` | `0` | `1` lets Gemini read messages of users who agree. Read [AI_GOVERNANCE.md](AI_GOVERNANCE.md) first |
| `GEMINI_API_KEY` | empty | The key. Without it, only the rules answer. Never put it into a file of the project |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Another Gemini model |
| `AI_TIME_LIMIT` | `4` | Seconds, 1 to 10. Then the rules answer alone |
| `AI_PER_MINUTE` | `10` | AI calls, all users together |
| `AI_PER_DAY` | `200` | AI calls in 24 hours, all users together. It starts again when the server restarts |

Behind a proxy, start uvicorn with `--forwarded-allow-ips` and the address of the proxy. Otherwise all users count as one.

## The most important rule

**The 112 card must show at once. It never waits for `/v1/chat`.**

1. Build the 112 card into your app, so that it shows even without internet or when this API is down.
2. When the user sends a message, call `/v1/triage` and `/v1/chat` at the same time.
3. Show the triage answer as soon as it arrives. Do not wait for chat.
4. If chat fails or is slow, keep the card. Never replace it with only an error message.
5. If the two answers differ in `urgency`, show the higher one.
6. Always show `notice`. The app has not called anyone.

## Endpoints

| Endpoint | Purpose |
| --- | --- |
| `GET /v1/health` | Is it running? |
| `POST /v1/triage` | Urgency and the 112 card, at once |
| `POST /v1/chat` | Reply, steps, contacts and one question |
| `GET /v1/contacts?state=&type=` | Helplines. Both filters are optional |
| `DELETE /v1/sessions/{session_id}` | Forget a session. Always 204, also for an unknown ID |

### GET /v1/health

<!-- check: GET /v1/health -->
```json
{
  "status": "ok",
  "mode": "mock",
  "schema_version": "1.1",
  "ai_available": false
}
```

`ai_available` is true if the AI is switched on and connected on the server. Show the user the AI choice only then. While you
wait for the answer, or if the request fails, hide the choice and do not send `allow_ai`. Nothing else may wait for it. The API never
says why the AI is off. True is no promise: a call can still fail, and then the rules answer.

### GET /v1/contacts

`type` is an incident type. Every state gets the national helplines for now. `state_supported` is true only for
Haryana.

<!-- check: GET /v1/contacts?state=Haryana&type=cyber_fraud -->
```json
{
  "state": "Haryana",
  "state_supported": true,
  "incident_type": "cyber_fraud",
  "contacts": [
    {
      "name": "Cyber fraud helpline",
      "number": "1930",
      "use_for": "Cyber fraud",
      "source": "https://www.ncw.gov.in/other-useful-helplines/",
      "last_checked": "2026-12-23"
    },
    {
      "name": "Emergency",
      "number": "112",
      "use_for": "Police, fire, medical",
      "source": "https://112.gov.in/",
      "last_checked": "2027-01-01"
    }
  ]
}
```

## The request

`/v1/triage` and `/v1/chat` take the same JSON. Unknown fields are refused.

| Field | Type | Needed | Meaning |
| --- | --- | --- | --- |
| `message` | text, 1 to 2000 characters | yes | What the user wrote |
| `session_id` | text or null | no | null for the first message, then the ID from the last chat reply |
| `language` | see below, or null | no | null: the app detects it. A very short reply without a clear language, such as "ok", "2" or "5 din", keeps the language of the chat |
| `state` | text or null | no | Accepted, but it changes nothing in chat yet |
| `incident_type` | see below, or null | no | Send it if the user pressed an incident button. If the message itself is about violence at home, the answer is about that, except after `cyber_fraud` |
| `allow_ai` | `true` or `false` | no | `true` only if the user has agreed that this message goes to Google. Ask an adult, never tick it for the user. null is refused |

## The five incidents

### 1. Road accident

The main case of the demo.

```js
const response = await fetch("http://127.0.0.1:8000/v1/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    "session_id": null,
    "message": "bike accident hua hai, dost ka khoon beh raha hai",
    "language": "hinglish",
    "state": "Haryana",
    "incident_type": null
  })
});
const answer = await response.json();
console.log(answer);
```

Full answer (`session_id` is different every time):

<!-- check: answer -->
```json
{
  "session_id": "0f8c2b7de1a94c55a3a1d6f0b7e21c94",
  "mode": "mock",
  "language": "hinglish",
  "incident_type": "road_accident",
  "user_role": "unknown",
  "urgency": "critical",
  "stage": "right_now",
  "reply": "Sabse pehle 112 par call karein. Phir agar zyada khoon beh raha ho, to zor se dabakar use rokein.",
  "steps": [
    {
      "order": 1,
      "text": "112 par call karein aur batayein ki aap kahan hain."
    },
    {
      "order": 2,
      "text": "Traffic se khud ko surakshit rakhein."
    },
    {
      "order": 3,
      "text": "Jahan zyada khoon beh raha ho, wahan saaf kapde se zor se dabayein aur dabaye rakhein."
    },
    {
      "order": 4,
      "text": "Ghayal vyakti ko uski jagah se na hatayein. Sirf tabhi hatayein jab wahan khatra ho, jaise aag ya traffic."
    },
    {
      "order": 5,
      "text": "Apne adhikar jaanein (saamanya jaankari, kanooni salah nahin): Agar aap nek neeyat se sadak durghatna ke peedit ki madad karte hain, to kanoon aapki raksha karta hai. Aapko apna naam batane ke liye majboor nahin kiya ja sakta."
    },
    {
      "order": 6,
      "text": "Apne adhikar jaanein (saamanya jaankari, kanooni salah nahin): Aspatal madad karne wale vyakti se emergency ilaaj ke paise nahin maang sakta."
    }
  ],
  "contacts": [
    {
      "name": "Emergency",
      "number": "112",
      "use_for": "Police, fire, medical",
      "source": "https://112.gov.in/",
      "last_checked": "2027-01-01"
    },
    {
      "name": "Emergency ambulance",
      "number": "108",
      "use_for": "Accidents and serious illness. It may not work in every state",
      "source": "https://nhm.gov.in/index1.php?lang=1&level=2&sublinkid=1217&lid=189",
      "last_checked": "2027-01-01"
    },
    {
      "name": "National Ambulance Service",
      "number": "102",
      "use_for": "Ambulance",
      "source": "https://india.gov.in/directory/helpline",
      "last_checked": "2026-12-23"
    },
    {
      "name": "National highway helpline",
      "number": "1033",
      "use_for": "National highway emergencies",
      "source": "https://pib.gov.in/PressReleasePage.aspx?PRID=2310140",
      "last_checked": "2026-12-23"
    }
  ],
  "next_question": "Kya woh vyakti hosh mein hai aur saans le raha hai?",
  "sources": [
    "https://112.gov.in/",
    "https://www.gov.uk/guidance/the-highway-code/annex-7-first-aid-on-the-road",
    "https://www.sja.org.uk/first-aid-advice/traffic-collision/",
    "https://www.resus.org.uk/library/2025-resuscitation-guidelines/first-aid-guidelines",
    "https://npcbvi.mohfw.gov.in/Douments/Training_Manuals/Expanded_services_HWC_non_Eye/Emergency_Care/Emergency_Care_Module_for_ASHA.pdf",
    "https://www.sja.org.uk/first-aid-advice/severe-bleeding/",
    "https://cpr.heart.org/en/resuscitation-science/2024-first-aid-guidelines",
    "https://www.sja.org.uk/first-aid-advice/head-injury/",
    "https://pib.gov.in/PressReleasePage.aspx?PRID=1660551",
    "https://pib.gov.in/PressReleasePage.aspx?PRID=2211227"
  ],
  "discreet_mode": false,
  "fallback_used": false,
  "ai_used": false,
  "notice": "Is app ne police ya ambulance ko call nahin kiya hai. Test version. Prakashit sources se likha gaya. Kisi doctor ya vakeel ne iski sameeksha nahin ki hai."
}
```

### 2. Medical emergency

The question depends on who needs help: the user, someone else or not clear.

```js
const response = await fetch("http://127.0.0.1:8000/v1/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    "session_id": null,
    "message": "My father has chest pain"
  })
});
const answer = await response.json();
console.log(answer);
```

Main parts of the answer:

<!-- check: part of the answer -->
```json
{
  "incident_type": "medical_emergency",
  "urgency": "critical",
  "stage": "right_now",
  "reply": "Call 112 now. This could be a heart attack.",
  "next_question": "Is the person awake and breathing?",
  "discreet_mode": false,
  "contacts": [
    {
      "number": "112"
    },
    {
      "number": "108"
    },
    {
      "number": "102"
    }
  ]
}
```

### 3. Violence

The first step is to get to a safe place. 112 is step 2.

```js
const response = await fetch("http://127.0.0.1:8000/v1/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    "session_id": null,
    "message": "Someone slapped me outside the shop"
  })
});
const answer = await response.json();
console.log(answer);
```

Main parts of the answer:

<!-- check: part of the answer -->
```json
{
  "incident_type": "violence",
  "urgency": "urgent",
  "stage": "right_now",
  "reply": "Get to a safe place first, then call 112.",
  "next_question": "Are you in a safe place right now?",
  "discreet_mode": false,
  "contacts": [
    {
      "number": "112"
    },
    {
      "number": "181"
    },
    {
      "number": "1098"
    },
    {
      "number": "15100"
    }
  ]
}
```

### 4. Domestic violence

`discreet_mode` is true: use a neutral page title, no sound and no notification, and offer a quick exit.

```js
const response = await fetch("http://127.0.0.1:8000/v1/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    "session_id": null,
    "message": "मेरे पति मुझे मारते हैं"
  })
});
const answer = await response.json();
console.log(answer);
```

Main parts of the answer:

<!-- check: part of the answer -->
```json
{
  "incident_type": "domestic_violence",
  "urgency": "urgent",
  "stage": "right_now",
  "reply": "इसमें आपकी कोई गलती नहीं है। आपकी सुरक्षा सबसे पहले है।",
  "next_question": "क्या अभी आपके लिए चैट करना सुरक्षित है?",
  "discreet_mode": true,
  "contacts": [
    {
      "number": "112"
    },
    {
      "number": "181"
    },
    {
      "number": "14490"
    },
    {
      "number": "1098"
    },
    {
      "number": "15100"
    }
  ]
}
```

### 5. Cyber fraud

This is not a danger to life, so the fraud helpline comes first and 112 second.

```js
const response = await fetch("http://127.0.0.1:8000/v1/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    "session_id": null,
    "message": "mere account se paise kat gaye",
    "incident_type": "cyber_fraud"
  })
});
const answer = await response.json();
console.log(answer);
```

Main parts of the answer:

<!-- check: part of the answer -->
```json
{
  "incident_type": "cyber_fraud",
  "urgency": "urgent",
  "stage": "right_now",
  "reply": "Jaldi karein. Abhi 1930 par call karein, phir apne bank ko.",
  "next_question": "Aapke account se paise kab nikle?",
  "discreet_mode": false,
  "contacts": [
    {
      "number": "1930"
    },
    {
      "number": "112"
    }
  ]
}
```

## Triage

```js
const response = await fetch("http://127.0.0.1:8000/v1/triage", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    "session_id": null,
    "message": "My father has chest pain"
  })
});
const answer = await response.json();
console.log(answer);
```

<!-- check: answer -->
```json
{
  "mode": "mock",
  "language": "english",
  "urgency": "critical",
  "danger_signs": [
    "chest pain"
  ],
  "emergency_card": {
    "name": "Emergency",
    "number": "112",
    "use_for": "Police, fire, medical",
    "source": "https://112.gov.in/",
    "last_checked": "2027-01-01"
  },
  "call_now": "Call 112 now and tell them your location.",
  "notice": "This app has not called the police or an ambulance. Test version. Written from published sources. Not reviewed by a doctor or lawyer."
}
```

`call_now` is one sentence for the card, in the user's language. `emergency_card` is always 112.

## Allowed values

| Field | Values |
| --- | --- |
| `language` | `english`, `hindi`, `hinglish` |
| `incident_type` | `road_accident`, `medical_emergency`, `violence`, `domestic_violence`, `cyber_fraud`, `unknown` |
| `urgency` | `critical`, `urgent`, `normal` |
| `stage` | `right_now`, `next_24_hours`, `next_weeks` |
| `user_role` | `victim`, `witness`, `family`, `unknown`. The mock always sends `unknown` |
| `mode` | `mock` |
| `danger_signs` | A list, often empty. See below |

`danger_signs` can contain: `amputation or crush`, `being followed`, `bleeding`, `break-in`, `call for help`, `chest pain`, `child abuse`, `childbirth`, `death`, `drowning`, `electric shock`, `fallen electric wire`, `fire`, `gas leak`, `harm to others`, `head injury`, `low blood sugar`, `no heartbeat`, `not breathing`, `not safe`, `overdose`, `poisoning`, `possible self-harm`, `seizure`, `self-harm`, `serious bite`, `serious burn`, `serious injury`, `severe allergy`, `shock or collapse`, `snakebite`, `strangling or choking`, `stroke`, `swallowed object`, `trapped or crushed`, `unconscious`, `very ill baby`, `violence now`, `weapon`. New ones can be added, so do not write code that
needs an exact list. Use `urgency` for decisions.

Other fields of the chat reply:

- `contacts`: show them in this order. In a critical case 112 is always first. For a gas
  leak, 1906 is second, and the call is step 4, because it must be made from outside.
- `next_question`: one question, or null. Ask it below the steps, never before them.
- `discreet_mode`: true means that someone at home may see the screen.
- `steps`: a first aid guide is chosen when exactly one fits, for example burn, snakebite or gas leak. If it is unclear, the
  general 112 reply is shown. The last steps can start with "Know your rights". They are general information, so you may
  show them smaller, but always below the other steps.
- `sources`: the web pages that the shown steps were written from. Empty for a refusal. A link does not mean that an
  expert has checked the step.
- `ai_used`: true if labels of the AI were used for this reply. The texts are always our fixed ones. Show a small note.
- `fallback_used`: true if the AI was asked and gave no usable answer, so the rules answered alone. The reply is complete,
  so do not show an error. Also true in the `fallback` test mode below. False if the AI is off or was not asked.

With `allow_ai: true`, a chat reply can take up to 4 seconds longer (`AI_TIME_LIMIT`). If the rules find a danger, the AI is
not asked and the reply comes at once. Triage never waits for the AI.

## Sessions

- The first chat reply gives a `session_id`. Send it with every later message, to chat and to triage.
- **Always use the ID from the newest chat reply.** An unknown or expired ID still gets help, under a new ID.
- A session ends 60 minutes after its last message, or when the server restarts without `SESSION_DB`. At most 10,000 are kept (`MAX_SESSIONS`).
- The server keeps labels only, such as "road accident" and "bleeding". It never keeps the message. Some labels are private
  too, such as "self-harm", "child abuse", "diabetes" or "the user is a child", so treat the session ID and the database file as secret.
- Once a session is critical, it stays critical.
- If a new message is clearly about another emergency, the reply has the steps for that one. The urgency never goes down.
- Triage never creates a session. For the first message, send `session_id: null` to both.
- Call `DELETE` when the user presses "clear" or quick exit.

## Errors

Every error has the same shape. The user's text is never repeated in it.

<!-- check: error -->
```json
{
  "error": {
    "code": "invalid_request",
    "message": "Missing or invalid: message",
    "trace_id": "4a0f6f0c8f0e4f5c9d0a6b1e2c3d4e5f"
  }
}
```

| Status | `code` | Meaning |
| --- | --- | --- |
| 400 | `bad_request` | The body could not be read |
| 404 | `not_found` | Wrong address |
| 405 | `method_not_allowed` | For example GET instead of POST |
| 413 | `too_large` | The body has more than 32,768 bytes. The longest message always fits |
| 422 | `invalid_request` | A field is missing or wrong. The message names the field |
| 429 | `rate_limited` | More than 120 requests in a minute. Wait for the number of seconds in the `Retry-After` header |
| 500 | `server_error` | Something broke. Keep the 112 card |

The messages for 413, 429 and 500 also say to call 112 in an emergency, and so does 422 when `message` has more than
2000 characters. `GET /v1/contacts` has no limit, so you can always
load the helplines. `state` may have up to 100 characters.

Every reply has an `X-Trace-Id` header. Give this ID when you report a problem, never the user's message.

## Test modes

Send the header `X-Mock-Scenario` to `/v1/chat` to test your error screens.

| Value | What happens |
| --- | --- |
| `slow` | The reply comes after 5 seconds. Your 112 card must already be there |
| `fallback` | A normal reply with `fallback_used: true` |
| `rate_limited` | 429 with `Retry-After` |
| `server_error` | 500 |

## Showing text safely

Put every text from the API on the page with `textContent`, never with `innerHTML`.
