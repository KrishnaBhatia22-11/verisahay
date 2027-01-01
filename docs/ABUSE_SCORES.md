# Abuse in indirect words: 40 messages

Few people write "I am a victim of abuse". They write "he keeps my salary card". On 1 January 2027, 40 new made-up messages were written in
English, Hindi and Hinglish: 32 about abuse, and 8 harmless ones with the same words. They were committed (81f2191) before anybody scored them.
The AI assistant that wrote them had not yet read the rules for abuse in that session. But **it is the same kind of AI that wrote the
rules,** so the messages are not independent. No person with experience of abuse has read them.

## The one fair score (word rules only, without AI)

| | Found | English | Hindi | Hinglish |
| --- | --- | --- | --- | --- |
| Abuse noticed, with any reply for abuse | **6 of 32** | 2 of 12 | 2 of 10 | 2 of 10 |
| Children who were hurt got the child helpline | **1 of 7** | | | |
| False alarms on harmless messages | 0 of 8 | | | |

**So before this change, the rules missed about four of five.** People who were missed got the general reply with 112 and "urgent", but no 181 and
no quiet mode. The IDs are in `tests/data/abuse_indirect_40.first_score.json`. A test checks that nobody edits that file.

## After tuning, so not a fair score

`app/indirect_abuse.py` was written after the first score, with these 40 messages open. On the same messages it finds 32 of 32, and
7 of 7 children, with 0 false alarms in 8. **This number only shows that the rules do what was asked. It says nothing about new messages.**
Another 41 wordings by the same author are in `tests/test_indirect_abuse.py`, with 20 harmless ones. They were used for tuning too.

## What went wrong

The first version of these rules took the place of other help. "A woman next door is screaming, there is a gas leak" got the text about abuse instead of the gas
steps, and "usne OTP poocha aur paise le liye" lost the number 1930. A hostile review by a second AI found this on the same day, with 10 false alarms on everyday
messages. Now an accident, a fire, gas and fraud by a stranger come first. The score on the 40 messages did not change. A second round found more of both kinds, and some abuse that the narrower rules had lost. Those messages are now tests. A list of other
reasons for a scream always has holes, so new mistakes of both kinds are likely.

## Still missed

- Any idea that is not in the list: control by religion, food, sleep, debt, a visa or an illness, abuse between flatmates, or at school.
- Long stories where the sign is spread over several sentences, and messages in other languages.
- Somebody who defends the other person ("he is only tired") without naming a sign.

Repeat it: `python -m scripts.score_abuse`. A new fair score needs new messages by other people, see [FAIR_TEST.md](FAIR_TEST.md).
