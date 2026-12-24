# Phase 3 plan: Layer 1

**The old plan, kept for comparison.** What was built, with Gemini and not with Groq, is in [PHASE3_REPORT.md](PHASE3_REPORT.md).

## Before the first call (Krishna)

1. The provider terms forbid high-risk use. Use made-up messages only, and ask Groq in writing before any real user.
2. Decide the model. Paid use is not allowed, so only a free tier is possible. Turn on Zero Data Retention.
3. A message set written by other people, locked before the prompt is written (`scripts/human_messages.py`).

## What Layer 1 does

It turns a message into labels. It writes no text for the user. The replies stay fixed.

```json
{
  "incident_type": "road_accident",
  "user_role": "witness",
  "danger_signs": ["bleeding"],
  "unknown": ["awake", "location"],
  "misuse": false,
  "unclear": false
}
```

## Order

1. The rules read the original message. **If they find a danger, the fixed critical reply goes out and no AI is asked.**
2. `/v1/triage` never waits for the AI.
3. For other messages: consent, then `privacy.mask`. Without consent, rules only.
4. The model gets the masked text as data between markers, and answers in strict JSON. Time limit: about 3 seconds.
5. Code checks the JSON: only known labels, no extra fields, no free text. Anything else is thrown away.
6. Code joins both results, picks a fixed reply, and stores labels as today.

## How the AI can only raise urgency

The model has no field for urgency. Code joins the danger signs, and adding a sign can only raise:

```python
signs = [*rule_signs, *(sign for sign in ai.danger_signs if sign in KNOWN_SIGNS and sign not in rule_signs)]
```

- No sign from the rules is ever removed. "Not dangerous" from the model changes nothing.
- `misuse` alone never causes a refusal, because a victim could be refused by mistake.
- The incident type may only move up the existing order, as today.
- Tests: a fake model that always says "harmless", one that obeys the user's text, one that is slow, one that sends
  broken JSON. With each, the urgency must be at least as high as with rules only. The 20,000 random conversations run
  with these fake models too.

## If it fails

Time over, limit reached, no network, wrong JSON, or a switch `USE_AI=0`: the rules answer alone, as today, with
`fallback_used: true`. After several errors, stop asking for a while, as `SafeStore` does with the file.

## How we measure that it helps

Same locked messages, three systems: rules only, AI only, both.

| Measure | Goal |
| --- | --- |
| Missed dangers and missed self-harm | Clearly fewer than rules only. This is the reason for Layer 1 |
| Dangers found by rules and lost with AI | 0 |
| False alarms on harmless messages | Report it. Decide the limit before scoring |
| Right reply (self-harm, victim, child) | Better than rules only |
| Difference between English, Hindi and Hinglish | Report each language |
| Same answer when asked 5 times | Report it |
| Time and cost for each message | Report it |

- Compare the same messages in pairs (McNemar's test), and show counts, not only percent. 40 messages are too few
  for a claim.
- Tune the prompt on other messages. Score the locked set once.
- **If both together do not miss clearly fewer dangers than rules only, do not add the AI.**

## Small steps

1. The join in code with fake models, and all tests above. No network.
2. The provider client behind one small interface, with key from the environment, time limit and fallback.
3. First calls with made-up messages, and the cost.
4. The locked set, scored once. Then decide.
