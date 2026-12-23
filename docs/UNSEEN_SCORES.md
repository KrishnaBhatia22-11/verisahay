# Scores on messages that the rules had never seen

The messages were written by the AI that also wrote the rules, so they are easier than messages from strangers. Each set was
committed before the first score. The first score is frozen: a test checks that nobody edits it.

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
