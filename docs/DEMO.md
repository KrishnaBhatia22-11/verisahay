# Demo in 2 minutes

Start it before, and open <http://127.0.0.1:8000> in a narrow window or on a screen that everybody can see:

```powershell
$env:SERVE_PAGE = "1"
.\.venv\Scripts\python.exe -m uvicorn app.main:app
```

**Never tap a number during a demo on a phone: 112 is a real emergency line.** On a computer, a click may open an app for calls. Use only made-up messages.

| Time | Do | Say |
| --- | --- | --- |
| 0:00 | Show the start page | "In an emergency people do not search well. VeriSahay gives the first steps and the right Indian number. 112, ambulance and child helpline are always here, even if everything else fails." |
| 0:15 | Type `Papa ke seene mein dard hai aur paseena aa raha hai` and press **Show me what to do** | "It reads English, Hindi and Hinglish. Fixed rules read the message, not an AI. In danger it shows one step at a time, with 112 first." |
| 0:35 | Open **Yeh kadam kyon?** (Why this step?), then press **Agla kadam** (Next step). The page now speaks Hinglish, like the message | "Most steps are written from a published source, which is one tap away. Our own cautions are marked. No doctor has reviewed the steps, and the page says so." |
| 0:50 | **Phir se shuru karein** (Start again), then the button for Hindi, then **घर पर सुरक्षित नहीं** | "For violence at home the page gets quiet: no pictures, no sound, a neutral tab name, and its offline copy is deleted." |
| 1:05 | **यह पेज छिपाएं**, then the Back button | "One tap hides it, and Back does not return to this visit. The history of the browser stays. We say that openly." |
| 1:15 | Open the page again and wait 3 seconds. Stop the server with Ctrl+C. Reload, and choose **Road accident** | "No internet, no server. The steps, pictures and numbers still open." |
| 1:30 | **About, limits and test results** | "This is the part I care about most. On 40 new messages about abuse in indirect words, the rules noticed only 6 of 32 at first. On two older sets more than half of the critical messages were rated too low. I show these numbers and did not change them." |
| 1:50 | Stay there | "So it is a test version, not a service. The next step is a fair test with messages from people who have never seen it, and a review by a doctor." |

**If somebody asks**
- *Is there AI inside?* "Optional, and off. It only sorts messages into fixed labels and can only add danger. It never writes a step. The person must agree first."
- *Is it ready for people?* "No. It was never deployed or used with real people, and no expert has reviewed it."
- *Why not just call 112?* "Yes, always do that first. This helps with what to do until help arrives, and with the other numbers."
