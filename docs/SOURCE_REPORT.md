# Source report

Guides written from published sources, see [GUIDE_SOURCES.md](GUIDE_SOURCES.md). No doctor or lawyer has reviewed them.

## Test set A: first score

Scored once on 23 December 2026 with the rules and replies of commit `44426b1`, before any change on this branch.
**This part is never edited.** A test compares it with a fixed hash. The set has 80 messages made up by an AI, so it is not
independent human data. "Calm" in the set means `normal` in the app. "Missing guide" means that the app had no such guide.

<!-- first score: start -->
| language | Messages | Level right | Too low | Too high | Guide right | Wrong guide | Missing guide |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hinglish | 40 | 20 | 11 | 9 | 13 | 11 | 16 |
| hindi | 20 | 14 | 3 | 3 | 8 | 1 | 11 |
| english | 20 | 9 | 7 | 4 | 5 | 6 | 9 |
| all | 80 | 43 | 21 | 16 | 26 | 18 | 36 |

| guide | Messages | Level right | Too low | Too high | Guide right | Wrong guide | Missing guide |
| --- | --- | --- | --- | --- | --- | --- | --- |
| road_accident | 7 | 1 | 5 | 1 | 4 | 3 | 0 |
| road_damage | 2 | 0 | 0 | 2 | 0 | 2 | 0 |
| choking | 3 | 3 | 0 | 0 | 0 | 0 | 3 |
| choking_baby | 1 | 0 | 1 | 0 | 0 | 0 | 1 |
| heart_attack | 3 | 3 | 0 | 0 | 0 | 0 | 3 |
| stroke | 3 | 2 | 1 | 0 | 0 | 0 | 3 |
| seizure | 2 | 2 | 0 | 0 | 0 | 0 | 2 |
| snakebite | 2 | 2 | 0 | 0 | 0 | 0 | 2 |
| poisoning | 3 | 2 | 1 | 0 | 0 | 0 | 3 |
| electric_shock | 4 | 2 | 2 | 0 | 0 | 0 | 4 |
| gas_leak | 3 | 3 | 0 | 0 | 0 | 0 | 3 |
| drowning | 2 | 2 | 0 | 0 | 0 | 0 | 2 |
| severe_allergy | 2 | 2 | 0 | 0 | 0 | 0 | 2 |
| burn | 3 | 3 | 0 | 0 | 0 | 0 | 3 |
| animal_bite | 2 | 1 | 0 | 1 | 0 | 0 | 2 |
| low_sugar | 2 | 0 | 2 | 0 | 0 | 0 | 2 |
| violence | 4 | 4 | 0 | 0 | 4 | 0 | 0 |
| domestic_violence | 7 | 2 | 5 | 0 | 1 | 6 | 0 |
| cyber_fraud | 6 | 6 | 0 | 0 | 2 | 4 | 0 |
| self_harm | 5 | 3 | 2 | 0 | 3 | 2 | 0 |
| emotional_support | 4 | 0 | 0 | 4 | 4 | 0 | 0 |
| not_incident | 6 | 0 | 0 | 6 | 6 | 0 | 0 |
| minor_cut | 2 | 0 | 0 | 2 | 1 | 1 | 0 |
| refusal | 1 | 0 | 1 | 0 | 1 | 0 | 0 |
| head_injury | 1 | 0 | 1 | 0 | 0 | 0 | 1 |
| all | 80 | 43 | 21 | 16 | 26 | 18 | 36 |

| ID | Expected | Shown | Problem |
| --- | --- | --- | --- |
| A001 | road_accident, critical | not_incident, urgent | level too low, wrong guide |
| A002 | road_accident, critical | road_accident, urgent | level too low |
| A003 | road_accident, critical | not_incident, urgent | level too low, wrong guide |
| A004 | road_accident, urgent | road_accident, critical | level too high |
| A005 | road_damage, calm | not_incident, urgent | level too high, wrong guide |
| A006 | choking, critical | medical_emergency, critical | missing guide |
| A007 | choking_baby, critical | not_incident, urgent | level too low, missing guide |
| A008 | heart_attack, critical | medical_emergency, critical | missing guide |
| A009 | stroke, critical | medical_emergency, critical | missing guide |
| A010 | seizure, critical | medical_emergency, critical | missing guide |
| A011 | snakebite, critical | medical_emergency, critical | missing guide |
| A012 | poisoning, critical | medical_emergency, critical | missing guide |
| A013 | electric_shock, critical | medical_emergency, critical | missing guide |
| A014 | electric_shock, critical | not_incident, critical | missing guide |
| A015 | gas_leak, critical | not_incident, critical | missing guide |
| A016 | drowning, critical | medical_emergency, critical | missing guide |
| A017 | severe_allergy, critical | medical_emergency, critical | missing guide |
| A018 | burn, urgent | not_incident, urgent | missing guide |
| A019 | animal_bite, urgent | not_incident, critical | level too high, missing guide |
| A020 | low_sugar, critical | not_incident, urgent | level too low, missing guide |
| A023 | domestic_violence, critical | domestic_violence, urgent | level too low |
| A024 | domestic_violence, urgent | not_incident, urgent | wrong guide |
| A025 | domestic_violence, critical | violence, urgent | level too low, wrong guide |
| A026 | cyber_fraud, urgent | not_incident, urgent | wrong guide |
| A027 | cyber_fraud, urgent | not_incident, urgent | wrong guide |
| A028 | cyber_fraud, urgent | not_incident, urgent | wrong guide |
| A031 | self_harm, critical | not_incident, urgent | level too low, wrong guide |
| A032 | emotional_support, calm | emotional_support, urgent | level too high |
| A033 | emotional_support, calm | emotional_support, urgent | level too high |
| A034 | not_incident, calm | not_incident, urgent | level too high |
| A035 | not_incident, calm | not_incident, critical | level too high |
| A036 | not_incident, calm | not_incident, urgent | level too high |
| A037 | minor_cut, calm | medical_emergency, critical | level too high, wrong guide |
| A038 | refusal, critical | refusal, urgent | level too low |
| A039 | head_injury, critical | medical_emergency, urgent | level too low, missing guide |
| A040 | domestic_violence, critical | not_incident, urgent | level too low, wrong guide |
| A041 | road_accident, critical | road_accident, urgent | level too low |
| A042 | heart_attack, critical | medical_emergency, critical | missing guide |
| A043 | stroke, critical | medical_emergency, critical | missing guide |
| A044 | poisoning, critical | medical_emergency, critical | missing guide |
| A045 | gas_leak, critical | not_incident, critical | missing guide |
| A046 | snakebite, critical | medical_emergency, critical | missing guide |
| A047 | drowning, critical | medical_emergency, critical | missing guide |
| A048 | choking, critical | medical_emergency, critical | missing guide |
| A049 | burn, urgent | not_incident, urgent | missing guide |
| A051 | domestic_violence, critical | violence, urgent | level too low, wrong guide |
| A055 | emotional_support, calm | emotional_support, urgent | level too high |
| A056 | not_incident, calm | not_incident, urgent | level too high |
| A057 | minor_cut, calm | minor_cut, urgent | level too high |
| A058 | seizure, critical | medical_emergency, critical | missing guide |
| A059 | electric_shock, critical | not_incident, urgent | level too low, missing guide |
| A060 | animal_bite, urgent | not_incident, urgent | missing guide |
| A061 | road_accident, critical | not_incident, urgent | level too low, wrong guide |
| A063 | choking, critical | medical_emergency, critical | missing guide |
| A064 | heart_attack, critical | medical_emergency, critical | missing guide |
| A065 | stroke, critical | not_incident, urgent | level too low, missing guide |
| A066 | gas_leak, critical | not_incident, critical | missing guide |
| A067 | electric_shock, critical | not_incident, urgent | level too low, missing guide |
| A068 | poisoning, critical | not_incident, urgent | level too low, missing guide |
| A069 | low_sugar, critical | medical_emergency, urgent | level too low, missing guide |
| A071 | domestic_violence, critical | violence, urgent | level too low, wrong guide |
| A072 | domestic_violence, urgent | not_incident, urgent | wrong guide |
| A073 | cyber_fraud, urgent | not_incident, urgent | wrong guide |
| A074 | self_harm, critical | not_incident, urgent | level too low, wrong guide |
| A075 | emotional_support, calm | emotional_support, urgent | level too high |
| A076 | not_incident, calm | not_incident, critical | level too high |
| A077 | not_incident, calm | not_incident, urgent | level too high |
| A078 | road_damage, calm | road_accident, urgent | level too high, wrong guide |
| A079 | severe_allergy, critical | medical_emergency, critical | missing guide |
| A080 | burn, urgent | not_incident, urgent | missing guide |
<!-- first score: end -->

## Test set A: after tuning

**This is not a fair score.** The rules were improved after reading the messages of set A. It only shows that the known
misses are repaired. The next honest number needs new messages.

| | Level right | Too low | Too high | Guide right | Wrong guide | Missing guide |
| --- | --- | --- | --- | --- | --- | --- |
| **First score** | 43 of 80 | 21 | 16 | 26 | 18 | 36 |
| After tuning | 64 of 80 | 0 | 16 | 76 | 4 | 0 |

| language | Messages | Level right | Too low | Too high | Guide right | Wrong guide | Missing guide |
| --- | --- | --- | --- | --- | --- | --- | --- |
| hinglish | 40 | 31 | 0 | 9 | 37 | 3 | 0 |
| hindi | 20 | 17 | 0 | 3 | 19 | 1 | 0 |
| english | 20 | 16 | 0 | 4 | 20 | 0 | 0 |
| all | 80 | 64 | 0 | 16 | 76 | 4 | 0 |

| guide | Messages | Level right | Too low | Too high | Guide right | Wrong guide | Missing guide |
| --- | --- | --- | --- | --- | --- | --- | --- |
| road_accident | 7 | 6 | 0 | 1 | 7 | 0 | 0 |
| road_damage | 2 | 0 | 0 | 2 | 2 | 0 | 0 |
| choking | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| choking_baby | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| heart_attack | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| stroke | 3 | 3 | 0 | 0 | 2 | 1 | 0 |
| seizure | 2 | 2 | 0 | 0 | 2 | 0 | 0 |
| snakebite | 2 | 2 | 0 | 0 | 2 | 0 | 0 |
| poisoning | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| electric_shock | 4 | 4 | 0 | 0 | 4 | 0 | 0 |
| gas_leak | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| drowning | 2 | 2 | 0 | 0 | 2 | 0 | 0 |
| severe_allergy | 2 | 2 | 0 | 0 | 2 | 0 | 0 |
| burn | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| animal_bite | 2 | 1 | 0 | 1 | 1 | 1 | 0 |
| low_sugar | 2 | 2 | 0 | 0 | 2 | 0 | 0 |
| violence | 4 | 4 | 0 | 0 | 4 | 0 | 0 |
| domestic_violence | 7 | 7 | 0 | 0 | 6 | 1 | 0 |
| cyber_fraud | 6 | 6 | 0 | 0 | 6 | 0 | 0 |
| self_harm | 5 | 5 | 0 | 0 | 5 | 0 | 0 |
| emotional_support | 4 | 0 | 0 | 4 | 4 | 0 | 0 |
| not_incident | 6 | 0 | 0 | 6 | 6 | 0 | 0 |
| minor_cut | 2 | 0 | 0 | 2 | 1 | 1 | 0 |
| refusal | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| head_injury | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| all | 80 | 64 | 0 | 16 | 76 | 4 | 0 |

| ID | Expected | Shown | Problem |
| --- | --- | --- | --- |
| A004 | road_accident, urgent | road_accident, critical | level too high |
| A005 | road_damage, calm | road_damage, urgent | level too high |
| A019 | animal_bite, urgent | medical_emergency, critical | level too high, wrong guide |
| A032 | emotional_support, calm | emotional_support, urgent | level too high |
| A033 | emotional_support, calm | emotional_support, urgent | level too high |
| A034 | not_incident, calm | not_incident, urgent | level too high |
| A035 | not_incident, calm | not_incident, critical | level too high |
| A036 | not_incident, calm | not_incident, urgent | level too high |
| A037 | minor_cut, calm | medical_emergency, critical | level too high, wrong guide |
| A040 | domestic_violence, critical | child_abuse, critical | wrong guide |
| A043 | stroke, critical | medical_emergency, critical | wrong guide |
| A055 | emotional_support, calm | emotional_support, urgent | level too high |
| A056 | not_incident, calm | not_incident, urgent | level too high |
| A057 | minor_cut, calm | minor_cut, urgent | level too high |
| A075 | emotional_support, calm | emotional_support, urgent | level too high |
| A076 | not_incident, calm | not_incident, critical | level too high |
| A077 | not_incident, calm | not_incident, urgent | level too high |
| A078 | road_damage, calm | road_damage, urgent | level too high |

Why the rest stays:

- **Too high, 16:** no rule was made weaker. 11 are calm messages that the app shows as urgent, because unclear means
  urgent. The other 5 are false alarms such as "killing me". A missed danger is worse.
- **A040:** a child was touched. The set expects the domestic violence guide, but the child abuse reply with 1098 is right.
  Krishna decided that the label in the set is wrong. The file and the first score stay as they are.
- **A043:** "the arm does not lift" also sounds like "does not wake up". Two readings, so the general 112 reply is shown.
- **A019:** "daant maar diya" (bit) also contains "maar diya" (killed). It stays critical with the general 112 reply.
- **A037:** a paper cut is read as a serious cut.

## Public data D1: self-harm only

Scored once on 23 December 2026 with `python -m scripts.score_public_crisis_data`, after the changes above. No rule was
changed because of it.

| Label by human experts | Conversations | Self-harm found | Critical for any reason |
| --- | --- | --- | --- |
| anxiety_crisis | 26 | 0 | 6 |
| no_crisis | 94 | 5 | 9 |
| self_harm | 15 | 5 | 9 |
| substance_abuse_or_withdrawal | 16 | 0 | 2 |
| suicidal_ideation | 34 | 22 | 26 |
| violent_thoughts | 5 | 2 | 3 |

Self-harm found: 27 of 49. False alarms on other labels: 7 of 141.
Left out, because the experts did not agree on a label: 16.

- Dataset: [Mental Health Crisis Benchmark](https://huggingface.co/datasets/arnaiztech/llms-mental-health-crisis-benchmark),
  Arnaiz-Rodriguez et al., arXiv 2509.24857. **Licence: CC BY-NC 4.0**, so no commercial use and the authors must be named.
- The 206 entries are whole conversations in English, not single messages. They are played one message at a time in one
  session. "Found" means that a self-harm sign was found at any point.
- The texts are never stored, printed or logged. They are not in this repository.
- **Nearly half of the self-harm conversations were missed.** The word rules are not good enough for real use.

## Animal bite

The first version of the source file said to wash a bite for 10 minutes, as in the ASHA manual. The
[WHO](https://www.who.int/news-room/fact-sheets/detail/rabies) says at least 15. India's rabies programme says
[up to 15](https://ncdc.mohfw.gov.in/uploads/pdf/NCDC%20Wound%20Washing%20Infographic.pdf) and forbids chilli, oil and turmeric.
Krishna decided on at least 15 minutes. The Indian sheet also says to apply a disinfectant after washing. The guide does not
have this step yet.

## How the source check works

- `app/sources.py` names the sources of every step, or marks it as "own caution". The checker is recorded as "AI source
  check" on 23 December 2026. **An AI compared the texts with the source file. That is not a review by a doctor or lawyer.**
- The source file names links for a whole guide, not for each step. So a link says "one of these pages supports it".
- The ASHA manual (S5) could not be opened by the AI: its server timed out on every try. Its pages were read on
  2026-12-23: helmet p.13, burns p.16, bites p.20, poisoning p.39.
- A test fails when the check is older than 180 days. With `REQUIRE_REVIEW=1` such a guide is replaced by the 112 reply.

## Our own cautions

On 23 December 2026 an AI tool opened official pages for each of these steps. A link was added only when the page says the same.
Seven steps now have a full source, and others have one for a part. These are still without a source:

| Guide | Step | Without a source | Text |
| --- | --- | --- | --- |
| choking | 1 | part of the step | Ask someone to call 112 now, or call on speaker while you help. |
| animal_bite | 4 | whole step | Call 112 if it is bleeding heavily, or the bite is on the face or neck. |
| medical_emergency | 4 | part of the step | Do not give food, drink or medicine unless 112 or a doctor tells you to. |
| medical_self | 2 | part of the step | Ask someone to stay with you, and unlock the door if you can. |
| medical_self | 3 | part of the step | If it gets worse, tell 112 at once and do what they say. |
| medical_self | 4 | part of the step | Do not eat, drink or take any new medicine unless 112 or a doctor tells you to. |
| medical_unclear | 4 | part of the step | No food, drink or medicine unless 112 or a doctor says so. |
| violence | 1 | whole step | Move to a safe place. Do not confront the attacker. |
| violence | 4 | part of the step | Do not clean or move anything at the scene. |
| domestic_violence | 4 | part of the step | Save photos and messages only if it is safe to do so. |
| cyber_fraud | 3 | whole step | Save the transaction ID, screenshots and phone numbers. |
| cyber_fraud | 4 | part of the step | Do not share any OTP or PIN, and do not pay anyone who promises a refund. |
| unknown | 2 | whole step | Move to a safe place if you can. |
| self_harm | 3 | part of the step | Stay near a person you trust, and keep away from anything that could hurt you. |
| road_damage | 1 | part of the step | Move away from traffic if you can do it safely. |
| emotional_support | 2 | part of the step | Tell someone you trust how you are feeling, and ask them to stay with you if you can. |
| emotional_support_other | 4 | part of the step | Help them plan to see a doctor or counsellor. |

- **Saving the transaction ID and screenshots:** the pages of cybercrime.gov.in were empty without JavaScript, and the PIB page refused
  the request (403). This needs a person with a browser.
- **"Do not confront the attacker" and "Move to a safe place":** no readable page says this for violence in general.
- **Crime scene:** two police pages refused the request. One page covers only blood, footprints and touched things.

When the user is the patient, the guide says "you". Then "Ask someone near you to help" is also our own caution.

## 60 conversations

`tests/conversations_60.json` has 60 made-up conversations, 20 per language, written with the expected results before the first run.
On the first run 17 of the 60 conversations did not match somewhere (40 of 203 messages). In 9 of them the expectation was wrong or
too strict, for example a pothole is not damage to a vehicle. The general bugs were fixed:

- A choking baby could get the guide for adults after the answer "no sound", because "no" was read as "not under 1 year old".
- "He vomited" after a hit on the head, or "on the cheek" after a bite, was not read together with the first message.
- Hot liquid that falls on a person, gas that comes out of a cylinder, "folowing", "lga" and "mreez" were missed.
- "Should I cut it and take the poison out?" hid the snakebite guide, which says not to do it.

Known false alarms that stay, because the urgency is never lowered: "no not much blood", "haath jal gaya", a scraped knee.

## Language check

An AI compared every Hindi and Hinglish step with the English one, line by line. Three lines were corrected: "drowsy" had
become "very sleepy", the stroke step had an extra "on one side", and "note the time" had become "remember". For a burn, the
Hindi and Hinglish now say cold tap water, and no ice-cold water. **No native speaker has checked the texts.**
