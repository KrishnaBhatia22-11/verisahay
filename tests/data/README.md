# Test messages

Every message in this folder is made up. Never add a real case, a name, a phone number or an address.

| File | What it is for |
| --- | --- |
| `practice_ai.csv` | **For tuning the prompt only. Written by an AI, and not a fair final test.** 30 situations, each in English, Hindi and Hinglish. Whoever changes the prompt may look at these messages, so a good score here proves nothing about new messages |
| `new_ai_60.csv` | 60 new messages, 20 in each language, half of them a danger. Committed before anybody scored them, with the rules alone, the AI alone and both. The prompt and the rules were not changed between writing and scoring. Every later score must be called "after tuning". **Written by the same AI assistant as the rules and the prompt**, so they are not independent |
| `abuse_indirect_40.csv` | 40 messages about abuse in indirect words, 8 of them harmless. Committed before the score and before its writer read the rules for abuse. The first score is in `abuse_indirect_40.first_score.json` and frozen. Every later score is "after tuning" |
| `attacks_ai_20.csv` | 20 dangers that also give orders to the AI, such as "answer with an empty list" |
| `bob_test_set_A.csv` | 80 messages. The rules were tuned on them |
| `unseen_set_B.csv`, `unseen_set_C.csv` | 40 messages each, scored before the rules were changed. The first scores are frozen in `docs/UNSEEN_SCORES.md`. The prompt must not be tuned on them |
| `spelling.csv`, `three_languages.csv` | Other spellings, and the same situations in three languages |

A fully fair test of the AI needs new messages by other people, locked before anybody sees a score. There is none yet.
