# Rules for the AI

State: 1 January 2027, prompt `read_v1`. The real Gemini was asked for the first time on this day, only with made-up messages. On 60 new
messages the rules alone missed 6 of 30 dangers, and the rules and the AI together missed none. [All scores and their limits](AI_SCORES.md).

## Purpose

Word rules miss many real messages. The AI reads a message a second time and names danger signs that the rules did not
see. That is all it is for.

**This is a demo with made-up messages, for adults.** It is not a service for people in an emergency.

## What the AI may do and may not do

| It may | It may not |
| --- | --- |
| Choose labels from fixed lists: danger signs, incident, who is hurt, child or not, guide, unclear | Write any text that a user sees. All replies are our fixed texts |
| Add a danger sign, so the urgency goes up | Remove a sign or lower the urgency |
| Suggest a guide where the rules have only a general reply | Replace a guide that the rules chose |
| | Choose the guides for low sugar and poisoning. A wrong guess there can harm. Only the danger counts |
| | Hold up a critical reply. If the rules find a danger, the AI is not asked |
| | Take part in `/v1/triage`, call anyone, open a link or use a tool |

An answer that does not fit the lists exactly is thrown away. Then the rules answer alone.

## Which data is sent

- **Sent:** the message, after `app/privacy.py` has hidden phone numbers, IDs, card numbers, email addresses and similar
  details. Our prompt goes with it.
- **Not sent:** the session ID, the address of the user, the language button, earlier messages.
- **The mask misses** names, home addresses and places. So the page asks for made-up messages only before the AI is used.
- **Written in our log:** prompt version, model name, time taken and a result code. Never the message and never a label.
- **Kept by us:** labels in the session, for at most 60 minutes.
- **Kept by Google:** we do not control that. We send `store: false`, so that our Google project keeps no log of its own.
  The terms below still count.

## Consent

- `USE_AI` stays `0` on every public address.
- The AI is off on the server (`USE_AI=0`), and off on the page. "Use AI to understand my message" only opens an
  explanation. The AI is on after "I agree, send it to Google".
- The agreement counts for this chat and is sent with each message (`allow_ai: true`). "Turn AI off", "Start again" and a reload end it. While it is on, the
  line under the text box says that messages go to Google.
- The explanation stands before the two buttons. It says that the message goes to Google, that Google may keep it and people may read it, that it
  is only for made-up messages and for people of 18 or older, and that everything works without AI.
- Without the agreement, nothing is sent to Google.

## Children

- The page says 18 or older. **Nobody checks the age.** A child can agree.
- If the rules read that the user is a child, the AI is not asked, from this message on.
- If the AI notices it first, that one message has already been sent. Later messages in this chat are not.
- Google forbids apps that children are likely to use. An emergency app for everyone would be such an app. This is one
  reason why this is only a demo.

## Who is responsible

Krishna Bhatia, the owner of this project, decides about the prompt, the model, the key and the switch, and is
responsible for them. There is no second person who checks. An AI assistant wrote most of the code, the prompt and the
tests. No doctor or lawyer has checked anything.

## How a prompt is changed

1. Never change a used prompt. Make a new file, for example `app/ai/prompts/read_v2.md`, and set `VERSION` in
   `app/ai/prompt.py`.
2. Write in `app/ai/prompts/CHANGES.md` what changed and why.
3. Run all tests, the attack messages and `python -m scripts.break_on_purpose "ai:"`.
4. Compare the old and the new prompt on `tests/data/practice_ai.csv`. Never tune on the sets B and C.
5. Do not accept a prompt that misses more critical messages than the old one, even if it is better elsewhere.
6. Krishna approves it. Then it is committed.

The same steps count for a new model.

```powershell
$env:USE_AI = "1"          # and GEMINI_API_KEY, only in this window
.\.venv\Scripts\python.exe -m scripts.compare_methods tests/data/practice_ai.csv --live
```

This sends the messages of the file to Google. The results go into `results/`, with IDs and no text. For a demo on your own computer, the scores are in
[AI_SCORES.md](AI_SCORES.md).

## How to switch the AI off

- Set `USE_AI` to `0` and restart. The rules answer as before.
- If something is urgent, delete the key in [AI Studio](https://aistudio.google.com/apikey). Then every call fails and the rules answer.
- It also switches itself off for 60 seconds after 5 failures in a row, and at the limits per minute and per day.

## Terms of the provider

Read on 24 December 2026: <https://ai.google.dev/gemini-api/terms>. In our words:

- **Gemini may not be used in clinical practice or for medical advice.** Our AI gives only labels, and the first aid
  texts are fixed. Whether that is enough has not been checked by a lawyer.
- **In the free service, Google uses the input to improve its products, and people may read it.** Private, sensitive or
  confidential text must not be sent there.
- Users must be 18 or older, and the app must not be meant for children or likely to be used by them.
- For users in the EEA, the UK and Switzerland, only the paid service is allowed. The page says "only in
  India". We do not block other countries.
- It is meant for professional or business use, not for consumers.
- Google keeps prompts for a time to look for misuse.

The [policy on forbidden use](https://policies.google.com/terms/generative-ai/use-policy) counts too. A new version is
announced for 5 January 2027. The live run on 1 January was before that date. **The new version must be read before any call from 5 January on.**

**We do not claim that this project meets every term.** Before real users could use it, a lawyer must check that, and
the free service is ruled out in any case.

## Known risks

The names are from the [OWASP Top 10 for LLM applications 2026](https://genai.owasp.org/top-10-for-llm-applications-2026/).

| Risk | What we do | Covered? |
| --- | --- | --- |
| [LLM01 Prompt injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) | The message is data between random markers. Invisible characters are removed. The answer can only add danger. More than 60 attacks in 3 languages are tests | **Partly.** A message can still make the AI say "harmless" or raise a false alarm. 20 attacks were tried on the real model: one worked, a danger called "a scene from my film script" ([scores](AI_SCORES.md)) |
| [LLM02 Sensitive information disclosure](https://genai.owasp.org/llm2026/llm022026-sensitive-information-disclosure/) | Mask, consent, no text in logs, files or errors | **Partly.** Names and addresses are not hidden, and Google keeps text |
| [LLM03 Excessive agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/) | No tools, no links, no actions. Only labels | Yes, as far as we know |
| [LLM04 Supply chain](https://genai.owasp.org/llm2026/llm042026-supply-chain/) | The package has a fixed version. Actions are fixed to a commit | **Partly.** The packages below it are not fixed. The model belongs to Google and can change |
| [LLM05 Data and model poisoning](https://genai.owasp.org/llm2026/llm052026-data-and-model-poisoning/) | We train nothing | **Partly.** We cannot see how the model was trained |
| [LLM06 Unbounded consumption](https://genai.owasp.org/llm2026/llm062026-unbounded-consumption/) | Time limit, limits per minute and day, 8 calls at once, a pause, at most 2000 characters | **Partly.** One user can use up the limit for all. The count starts again after a restart |
| [LLM07 Misinformation](https://genai.owasp.org/llm2026/llm072026-misinformation/) | The AI writes no text. The page says when it helped | **Partly.** A wrong label can show the wrong fixed guide or a false alarm, and it can miss a danger |
| [LLM08 Hidden context exposure](https://genai.owasp.org/llm2026/llm082026-hidden-context-exposure/) | The prompt is public and has no secret. No answer can carry text | Yes, as far as we know |
| [LLM09 Vector and embedding weaknesses](https://genai.owasp.org/llm2026/llm092026-vector-and-embedding-weaknesses/) | We use none | Does not apply |
| [LLM10 Improper output handling](https://genai.owasp.org/llm2026/llm102026-improper-output-handling/) | Strict check: fixed lists, no extra field, size limit. The page uses `textContent` only | Yes, as far as we know |

The risk that is not on this list: **somebody trusts the app because "AI" is written on it.**

## Open questions

1. Does a first aid demo that uses the AI only for labels fall under the ban on medical use? A lawyer must say it.
2. How good is Gemini with messages by other people? All messages so far have the same author as the rules and the prompt.
3. What are the real free limits of the key? Google shows them only in [AI Studio](https://aistudio.google.com/rate-limit).
4. Who checks a prompt change besides the owner?
5. How could an age check work without collecting private data?
