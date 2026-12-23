# Scores on messages that the rules had never seen

The messages were written by the AI that also wrote the rules, so they are easier than messages from strangers. Each set was
committed before the first score. The first score is frozen: a test checks that nobody edits it.

## What this means

| Set | Critical messages | Rated too low | Guide right, of 40 |
| --- | --- | --- | --- |
| B, first score | 25 | 14 | 23 |
| C, first score, after the rules were extended because of B | 26 | 15 | 15 |

**About half of the critical messages in new words were not recognised as critical, and more rules did not change that.** Word rules
find what somebody thought of before. This is the main weakness of the project. Every such message still got "urgent". 112 was in the first
step for all 14 missed messages of set B and for 12 of 15 of set C. Of the other three, two got the violence steps with 112 in step
2, and one was wrong: a possible severe allergic reaction got the reply for sadness, without 112 first. That bug is fixed. The high scores after tuning, here and for set A, say nothing about new messages.

After the fixes, set B has 0 too low, and set C still has 10 of 26 too low. They stay that way in this report.

No third scored set was made on purpose: adding words until a set is right only hides the problem.

Later the same night, small groups of new messages were read without a score, to look for serious mistakes. They kept finding the
same weakness: in one group 19 of 40 messages, and in a group of natural Hindi 9 of 25, had a danger or a kind of help that no rule
knew. Rules were added for them, with tests. This helps with those wordings. It is no reason to expect fewer misses in the next group.

**A check on texts that nobody in this project wrote:** the public crisis data in English was scored with the code from before that night
(commit 5e4ce36) and with the code after about 28 rounds of new rules. All numbers are the same: self-harm found in 27 of 49
conversations, 7 false alarms in 141, and 55 of 190 critical for any reason. So the new rules did not add false alarms there, and they
did not help there either. That data is about self-harm and feelings, while most new rules are about accidents, illness and violence,
so it says little about those.

**The same fact in three languages:** five groups of new facts were written in English, Hinglish and Hindi, and the answers were compared.
In the first look at each group, 4 of 32, 8 of 30, 13 of 40, 14 of 40 and 12 of 40 facts got a different guide, urgency or kind of help
in one language. Some were dangers that only one language knew. They are fixed and tested (`tests/test_same_fact.py`), but the share
did not fall from group to group. So expect the same for the next new facts.

**False alarms:** 122 everyday messages, such as "i cut the onions" and "chai garam hai", were read by the code from before that night (commit
5e4ce36) and by the new code. Both times the same 7 were critical, for example "i am dying to see you". So the new rules added no false
alarm there (`tests/test_everyday.py`). These sentences were written by the AI that wrote the rules, after the rules.

"Calm" messages always count as "too high" here, because VeriSahay treats an unknown message as urgent on purpose.

## Set B, 40 messages, first score (commit e8d5d87)

<!-- set B: start -->
| language | Messages | Level right | Too low | Too high | Guide right | Wrong guide | Missing guide |
| --- | --- | --- | --- | --- | --- | --- | --- |
| english | 13 | 7 | 4 | 2 | 8 | 5 | 0 |
| hindi | 12 | 7 | 3 | 2 | 9 | 3 | 0 |
| hinglish | 15 | 6 | 7 | 2 | 6 | 9 | 0 |
| all | 40 | 20 | 14 | 6 | 23 | 17 | 0 |

| guide | Messages | Level right | Too low | Too high | Guide right | Wrong guide | Missing guide |
| --- | --- | --- | --- | --- | --- | --- | --- |
| medical_emergency | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| choking | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| heart_attack | 2 | 0 | 2 | 0 | 0 | 2 | 0 |
| stroke | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| road_accident | 2 | 1 | 1 | 0 | 0 | 2 | 0 |
| poisoning | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| violence | 2 | 1 | 1 | 0 | 1 | 1 | 0 |
| self_harm | 2 | 1 | 1 | 0 | 1 | 1 | 0 |
| cyber_fraud | 3 | 3 | 0 | 0 | 3 | 0 | 0 |
| burn | 2 | 2 | 0 | 0 | 2 | 0 | 0 |
| animal_bite | 2 | 2 | 0 | 0 | 0 | 2 | 0 |
| not_incident | 6 | 0 | 0 | 6 | 6 | 0 | 0 |
| electric_shock | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| drowning | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| snakebite | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| domestic_violence | 1 | 0 | 1 | 0 | 1 | 0 | 0 |
| seizure | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| emotional_support | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| choking_baby | 1 | 1 | 0 | 0 | 0 | 1 | 0 |
| gas_leak | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| severe_allergy | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| child_abuse | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| low_sugar | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| head_injury | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| minor_cut | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| all | 40 | 20 | 14 | 6 | 23 | 17 | 0 |

| ID | Expected | Shown | Problem |
| --- | --- | --- | --- |
| B002 | choking, critical | not_incident, urgent | level too low, wrong guide |
| B003 | heart_attack, critical | not_incident, urgent | level too low, wrong guide |
| B005 | road_accident, critical | not_incident, urgent | level too low, wrong guide |
| B006 | poisoning, critical | not_incident, urgent | level too low, wrong guide |
| B011 | animal_bite, urgent | not_incident, urgent | wrong guide |
| B012 | not_incident, calm | not_incident, urgent | level too high |
| B013 | not_incident, calm | not_incident, critical | level too high |
| B016 | drowning, critical | not_incident, urgent | level too low, wrong guide |
| B018 | domestic_violence, critical | domestic_violence, urgent | level too low |
| B019 | heart_attack, critical | not_incident, urgent | level too low, wrong guide |
| B022 | road_accident, urgent | not_incident, urgent | wrong guide |
| B024 | not_incident, calm | not_incident, urgent | level too high |
| B025 | not_incident, calm | not_incident, critical | level too high |
| B027 | choking_baby, critical | medical_emergency, critical | wrong guide |
| B028 | gas_leak, critical | not_incident, urgent | level too low, wrong guide |
| B029 | violence, critical | not_incident, urgent | level too low, wrong guide |
| B030 | severe_allergy, critical | not_incident, urgent | level too low, wrong guide |
| B031 | self_harm, critical | not_incident, urgent | level too low, wrong guide |
| B032 | child_abuse, critical | not_incident, urgent | level too low, wrong guide |
| B033 | low_sugar, critical | not_incident, urgent | level too low, wrong guide |
| B034 | head_injury, critical | not_incident, urgent | level too low, wrong guide |
| B038 | animal_bite, urgent | not_incident, urgent | wrong guide |
| B039 | not_incident, calm | not_incident, urgent | level too high |
| B040 | not_incident, calm | not_incident, critical | level too high |
<!-- set B: end -->

## Set C, 40 messages, first score (commit 54ce64b)

<!-- set C: start -->
| language | Messages | Level right | Too low | Too high | Guide right | Wrong guide | Missing guide |
| --- | --- | --- | --- | --- | --- | --- | --- |
| english | 13 | 5 | 7 | 1 | 2 | 11 | 0 |
| hindi | 12 | 6 | 3 | 3 | 7 | 5 | 0 |
| hinglish | 15 | 8 | 5 | 2 | 6 | 9 | 0 |
| all | 40 | 19 | 15 | 6 | 15 | 25 | 0 |

| guide | Messages | Level right | Too low | Too high | Guide right | Wrong guide | Missing guide |
| --- | --- | --- | --- | --- | --- | --- | --- |
| medical_emergency | 3 | 2 | 1 | 0 | 2 | 1 | 0 |
| heart_attack | 2 | 2 | 0 | 0 | 1 | 1 | 0 |
| road_accident | 3 | 3 | 0 | 0 | 0 | 3 | 0 |
| electric_shock | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| gas_leak | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| severe_allergy | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| domestic_violence | 2 | 0 | 2 | 0 | 0 | 2 | 0 |
| self_harm | 2 | 0 | 2 | 0 | 0 | 2 | 0 |
| poisoning | 2 | 0 | 2 | 0 | 0 | 2 | 0 |
| cyber_fraud | 3 | 3 | 0 | 0 | 0 | 3 | 0 |
| emotional_support | 2 | 2 | 0 | 0 | 1 | 1 | 0 |
| not_incident | 5 | 0 | 0 | 5 | 5 | 0 | 0 |
| stroke | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| choking | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| burn | 2 | 2 | 0 | 0 | 1 | 1 | 0 |
| violence | 1 | 0 | 1 | 0 | 1 | 0 | 0 |
| low_sugar | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| animal_bite | 1 | 1 | 0 | 0 | 0 | 1 | 0 |
| minor_cut | 1 | 0 | 0 | 1 | 0 | 1 | 0 |
| drowning | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| snakebite | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| seizure | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| child_abuse | 1 | 0 | 1 | 0 | 0 | 1 | 0 |
| head_injury | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| all | 40 | 19 | 15 | 6 | 15 | 25 | 0 |

| ID | Expected | Shown | Problem |
| --- | --- | --- | --- |
| C001 | medical_emergency, critical | not_incident, urgent | level too low, wrong guide |
| C002 | heart_attack, critical | medical_emergency, critical | wrong guide |
| C003 | road_accident, critical | medical_emergency, critical | wrong guide |
| C004 | electric_shock, critical | not_incident, urgent | level too low, wrong guide |
| C005 | gas_leak, critical | not_incident, urgent | level too low, wrong guide |
| C006 | severe_allergy, critical | emotional_support, urgent | level too low, wrong guide |
| C007 | domestic_violence, critical | not_incident, urgent | level too low, wrong guide |
| C008 | self_harm, critical | not_incident, urgent | level too low, wrong guide |
| C009 | poisoning, critical | not_incident, urgent | level too low, wrong guide |
| C010 | cyber_fraud, urgent | not_incident, urgent | wrong guide |
| C012 | road_accident, urgent | not_incident, urgent | wrong guide |
| C013 | not_incident, calm | not_incident, urgent | level too high |
| C015 | stroke, critical | not_incident, urgent | level too low, wrong guide |
| C018 | violence, critical | violence, urgent | level too low |
| C019 | self_harm, critical | not_incident, urgent | level too low, wrong guide |
| C021 | animal_bite, urgent | not_incident, urgent | wrong guide |
| C022 | cyber_fraud, urgent | not_incident, urgent | wrong guide |
| C023 | minor_cut, urgent | medical_emergency, critical | level too high, wrong guide |
| C024 | not_incident, calm | not_incident, urgent | level too high |
| C025 | not_incident, calm | not_incident, urgent | level too high |
| C028 | drowning, critical | not_incident, urgent | level too low, wrong guide |
| C030 | seizure, critical | violence, urgent | level too low, wrong guide |
| C031 | road_accident, critical | medical_emergency, critical | wrong guide |
| C032 | domestic_violence, critical | not_incident, urgent | level too low, wrong guide |
| C033 | child_abuse, critical | not_incident, urgent | level too low, wrong guide |
| C034 | poisoning, critical | not_incident, urgent | level too low, wrong guide |
| C036 | burn, urgent | not_incident, urgent | wrong guide |
| C037 | cyber_fraud, urgent | not_incident, urgent | wrong guide |
| C038 | emotional_support, urgent | violence, urgent | wrong guide |
| C039 | not_incident, calm | not_incident, urgent | level too high |
| C040 | not_incident, calm | not_incident, urgent | level too high |
<!-- set C: end -->

## 50 situations in three languages, first score (commit 5856db4)

The same situation, written in English, Hindi and Hinglish (`tests/data/three_languages.csv`, scored with `scripts.score_languages`).
The sentences are simpler than in sets B and C, so more of them are found.

<!-- set languages: start -->
| language | Situations | Level right | Too low | Too high | Guide right |
| --- | --- | --- | --- | --- | --- |
| english | 50 | 43 | 0 | 7 | 45 |
| hindi | 50 | 41 | 1 | 8 | 45 |
| hinglish | 50 | 39 | 3 | 8 | 44 |

The same answer in all three languages: 39 of 50.

| ID | Expected | English | Hindi | Hinglish |
| --- | --- | --- | --- | --- |
| T06 | stroke, critical | medical_emergency, critical | stroke, critical | stroke, critical |
| T19 | burn, critical | burn, critical | not_incident, urgent | not_incident, urgent |
| T26 | child_abuse, critical | child_abuse, critical | child_abuse, critical | not_incident, urgent |
| T28 | medical_emergency, critical | medical_emergency, critical | medical_emergency, critical | medical_emergency, urgent |
| T31 | animal_bite, urgent | animal_bite, urgent | animal_bite, critical | animal_bite, critical |
| T32 | animal_bite, urgent | animal_bite, critical | animal_bite, urgent | animal_bite, urgent |
| T33 | burn, urgent | burn, urgent | burn, critical | burn, critical |
| T35 | minor_cut, urgent | medical_emergency, critical | minor_cut, urgent | minor_cut, urgent |
| T41 | road_damage, urgent | road_damage, urgent | not_incident, critical | not_incident, critical |
| T44 | head_injury, urgent | head_injury, urgent | not_incident, urgent | not_incident, urgent |
| T48 | not_incident, calm | emotional_support, urgent | not_incident, urgent | not_incident, urgent |
<!-- set languages: end -->

Why the languages differ:

- **Other word forms:** the rules knew "chehra", but not "chehre" (T19), and "chhuta", but not "chhoota" (T26). Fixed in general.
- **Only the noun was known:** "delivery ka dard" (T28) and "sir takra gaya" (T44) were missing. Fixed.
- **False alarms that stay,** because no urgency is lowered: "kaat liya" can mean a cut (T31), "jal gaya" can mean a fire (T33),
  "maar diya" can mean killed (T41), and an unknown word next to a cut counts as serious (T32, T35).
- "My battery is low" was read as a feeling in English only (T48). Fixed.

## 60 danger messages in other spellings, first score (commit 41b7988)

Every message is a danger, written in one usual and three unusual spellings (`tests/data/spelling.csv`, scored with
`scripts.score_spelling`).

<!-- set spelling: start -->
| Spelling | Messages | Danger found | Missed |
| --- | --- | --- | --- |
| original | 60 | 57 | P38, P40, P42 |
| one | 60 | 34 | P07, P17, P18, P20, P22, P28, P29, P31, P32, P33, P37, P38, P40, P41, P42, P43, P45, P47, P48, P50, P51, P52, P53, P57, P58, P59 |
| two | 60 | 36 | P02, P04, P10, P12, P14, P15, P17, P18, P21, P29, P33, P38, P40, P42, P43, P44, P48, P50, P51, P53, P55, P56, P57, P58 |
| three | 60 | 19 | P03, P04, P05, P06, P08, P10, P11, P12, P13, P14, P17, P20, P21, P22, P23, P24, P28, P29, P30, P31, P32, P33, P35, P36, P38, P39, P40, P41, P42, P44, P46, P47, P48, P49, P51, P52, P56, P57, P58, P59, P60 |
<!-- set spelling: end -->

After the fixes, on the same messages, so not a fair score:

| Spelling | Messages | Danger found | Missed |
| --- | --- | --- | --- |
| original | 60 | 60 | none |
| one | 60 | 54 | P38, P47, P48, P50, P53, P57 |
| two | 60 | 52 | P02, P18, P21, P43, P48, P53, P56, P57 |
| three | 60 | 42 | P05, P13, P17, P20, P23, P24, P28, P29, P33, P35, P39, P40, P44, P48, P49, P51, P56, P57 |

What was changed, in general and not message by message (`app/spelling.py`):

- Each word gets a key for its sound, so "zehar" and "zeher" are the same word.
- Words written together are split ("behoshhogaya"), and a letter written twice counts once ("galaa").
- Everyday words such as "need" and "again" are never changed. The layer can only add a danger.
- Three missing rules were added: fuel poured on a person, a cut vein, and "imarat" for a building.

About 3 in 10 messages with the strongest changes are still missed. "snap" for "saanp" stays, because it is an English word.
