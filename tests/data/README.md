# Test messages

Every message in this folder is made up. Never add a real case, a name, a phone number or an address.

| File | What it is for |
| --- | --- |
| `practice_ai.csv` | **For tuning the prompt only. Written by an AI, and not a fair final test.** 30 situations, each in English, Hindi and Hinglish. Whoever changes the prompt may look at these messages, so a good score here proves nothing about new messages |
| `bob_test_set_A.csv` | 80 messages. The rules were tuned on them |
| `unseen_set_B.csv`, `unseen_set_C.csv` | 40 messages each, scored before the rules were changed. The first scores are frozen in `docs/UNSEEN_SCORES.md`. The prompt must not be tuned on them |
| `spelling.csv`, `three_languages.csv` | Other spellings, and the same situations in three languages |

A fair final test of the AI needs new messages by other people, locked before anybody sees a score. There is none yet.
