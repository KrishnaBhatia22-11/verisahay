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
