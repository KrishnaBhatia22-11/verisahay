"""Choose a first aid guide. Must not import FastAPI.

This never changes the urgency. If no guide fits, two guides fit or it is unclear, there is no guide and the general
medical reply with the emergency number is shown.
"""

from collections.abc import Iterable
from typing import Literal, get_args

from app import rules
from app.danger_for_guides import DIABETES, SNAKE_NEAR
from app.danger_two_parts import (
    ASTHMA,
    ASTHMA_ATTACK,
    CHEMICAL_IN_EYE,
    CHEMICAL_ON_SKIN,
    FEVER,
    FOOD_IN_THROAT,
    HEAT_AND_CONFUSED,
    HEAT_STROKE,
    HIGH_SUGAR,
    HOT_AND_CONFUSED,
)
from app.people import Who
from app.replies import ReplyKey
from app.text import words

# What a message says about the guide. The names in NOT_A_GUIDE are only facts for later messages. "choking_child" is a
# child that chokes while the age is unknown.
Hint = Literal[
    "choking", "choking_baby", "burn", "seizure", "poisoning", "snakebite", "electric_shock", "gas_leak", "drowning",
    "heart_attack", "stroke", "severe_allergy", "head_injury", "low_sugar", "animal_bite", "choking_child", "diabetes", "high_sugar", "bleeds_inside", "snake_near", "not_awake", "head",
    "chemical_burn", "chemical_eye", "heatstroke", "nosebleed", "asthma_attack", "severed_part", "ill_baby", "swallowed_object",
    "has_asthma", "age_under_one", "age_over_one", "child_is_missing", "user_is_child", "witness", "victim",
    "breath_is_hard",
]
NOT_A_GUIDE: frozenset[Hint] = frozenset(
    {"diabetes", "bleeds_inside", "snake_near", "not_awake", "head", "has_asthma", "age_under_one", "age_over_one", "child_is_missing", "user_is_child", "witness", "victim", "breath_is_hard"}
)
HINTS: tuple[Hint, ...] = get_args(Hint)

_BY_SIGN: dict[str, Hint] = {
    "chest pain": "heart_attack",
    "stroke": "stroke",
    "seizure": "seizure",
    "snakebite": "snakebite",
    "electric shock": "electric_shock",
    "fallen electric wire": "electric_shock",
    "gas leak": "gas_leak",
    "drowning": "drowning",
    "severe allergy": "severe_allergy",
    "head injury": "head_injury",
    "serious burn": "burn",
}
_NOT_AWAKE = {"unconscious", "shock or collapse"}
# Signs that may come together with a guide. Any other sign makes it unclear.
_FITS_WITH: dict[str, set[str]] = {
    "choking": {"strangling or choking", "not breathing", "swallowed object"},
    "choking_baby": {"strangling or choking", "not breathing", "swallowed object", "very ill baby"},
    "burn": {"serious burn", "fire"},
    "seizure": {"seizure", *_NOT_AWAKE},
    "poisoning": {"poisoning", "overdose", rules.POSSIBLE_SELF_HARM, *_NOT_AWAKE},
    # "Should I cut it with a knife and suck out the poison?" The guide says no.
    "snakebite": {"snakebite", "weapon", "poisoning"},
    "heart_attack": {"chest pain"},
    "stroke": {"stroke", "shock or collapse"},
    "severe_allergy": {"severe allergy", "not breathing", "strangling or choking"},
    "head_injury": {"head injury", "shock or collapse"},
    "low_sugar": {"low blood sugar"},
    "animal_bite": {"serious bite"},
    # After an acid attack the violence steps stay around this guide, see app/core.py.
    "chemical_burn": {"serious burn", "weapon", "shock or collapse", "violence now", "being followed", "child abuse"},
    "chemical_eye": {"serious burn", "weapon", "violence now", "being followed", "child abuse"},
    "heatstroke": {"shock or collapse", "unconscious"},
    "nosebleed": set(),
    "asthma_attack": {"not breathing", "seizure"},  # "dame ka daura" is an asthma attack
    "severed_part": {"amputation or crush", "serious injury", "serious bite", "weapon"},
    "ill_baby": {"very ill baby", "not breathing", "shock or collapse"},
    "swallowed_object": {"swallowed object"},
}
_NO_AIR = {"not breathing", "strangling or choking"}
CHEMICALS: frozenset[Hint] = frozenset({"chemical_burn", "chemical_eye"})
# The first steps keep the helper alive, so these stay whatever else happened.
_ALWAYS: frozenset[Hint] = frozenset({"electric_shock", "gas_leak", "drowning"})
# "Do not touch the person" and "no switches" also win when an ordinary guide fits too, such as a burn.
# With both, gas wins: one says to switch the power off, the other says to touch no switch.
_WINS: frozenset[Hint] = frozenset({"electric_shock", "gas_leak"})
# Only a helper can do these. The user themself gets the reply that speaks to them.
_ONLY_FOR_HELPERS: frozenset[Hint] = frozenset({"choking", "choking_baby", "seizure", "drowning", "electric_shock"})

_BODY_PART = (
    r"(?:hands?|palms?|fingers?|thumb|arms?|legs?|foot|feet|face|skin|thigh|wrist|tongue|haa?th|ha+theli|ungli\S*|pair|baa?ju|chehr\S*"
    r"|jaa?ngh|jeebh|tvacha|हाथ|हथेली|उंगली\S*|पैर|बाजू|चेहर\S*|जांघ|त्वचा)"
)
_HOT = r"(?:hot|boiling|garam|ubal\S*|khaul\S*|गरम|गर्म|उबल\S*|खौल\S*)"
_HOT_THING = (
    r"(?:oil|water|milk|tea|coffee|soup|iron|pan|stove|tawa|press|cooker|kadhai|silencer|tel|paa?ni|doodh|chai|dal"
    r"|तेल|पानी|दूध|चाय|दाल|तवा|तवे|प्रेस|कुकर|कढ़ाई|साइलेंसर)"
)
_SOMEONE = (
    r"(?:son|daughter|baby|child|kid|boy|girl|mother|father|mom|mum|dad|sister|brother|wife|husband|friend|bac+h+\S*|bet[aei]|bhai|behen"
    r"|bahan|mummy|maa|papa|pati|patni|dost|बच्च\S*|बेट\S*|भाई|बहन|मां|मम्मी|पापा|पति|पत्नी|दोस्त)"
)
_BURNT = r"(?:burn(?:t|ed|s|ing)?|scald\S*|jal (?:<gone>)|jala|jali|jhulas\S*|जल (?:<gone>)|जला|जली|झुलस\S*)"
_BURN = words(
    r"(?<=^ )(?:burns?|burnt|burned)(?= $)|jal (?:gaya|gayi|gai) (?:haa?th|pair|ungli\S*)",
    rf"(?:i|im|he|hes|she|shes|they|we|{_SOMEONE})(?: (?:am|is|are|was|were|got|been|has|have|badly))* (?:burnt|burned)(?! (?:out|the|down|calories|a|my|his|her|our|their|some) )",
    rf"{_BODY_PART}~3 {_BURNT}|{_BURNT}~3 {_BODY_PART}",
    rf"{_HOT}~1 {_HOT_THING}~6 {_BODY_PART}|{_BODY_PART}~5 {_HOT}~1 {_HOT_THING}",
    rf"{_HOT}~1 {_HOT_THING}~4 (?:on|over)~1 (?:me|us|him|her|them|{_SOMEONE})(?! (?:phone|laptop|dress|shirt|table|bed|bag|book|car|clothes) )",
    rf"(?:mujh|mere|us|uske|un|unke|{_SOMEONE}|मुझ|मेरे|उस|उसके) (?:par|pe|upar|पर|ऊपर|के ऊपर)~2 {_HOT}~1 {_HOT_THING}",
    rf"(?:touch\S*|spill\S*|splash\S*)~3 {_HOT}~1 {_HOT_THING}",
    # What people put on a burn, or what sticks to it
    r"(?:ice|toothpaste|tooth paste|butter|oil|ghee|cream|honey|turmeric|haldi|ointment|colgate)~2 (?:on|to|over)~2 burns?(?! pile )"
    r"|stuck~2 (?:to|on|in)~2 burns?|burns? from (?:an? |the )?(?:iron|stove|oven|pan|oil|tea|water|steam|fire|silencer|cooker|cracker)",
    r"(?:hot|boiling|molten|melted)~1 (?:tar|plastic|wax|metal)~2 (?:on|over)~1 (?:my|his|her|me|him)",
    r"(?:jale|जले)~1 (?:par|pe|पर|पे)~2 (?:barf|toothpaste|colgate|ghee|haldi|tel|makkhan|chipak\S*|बर्फ|टूथपेस्ट|कोलगेट|घी|हल्दी|तेल|मक्खन|चिपक\S*)",
    r"(?:acid|chemical|teza+b|तेजाब)~3 (?:burn\S*|jal\S*|जल\S*)|(?:chhaa?l[ae]|छाल[ाे]|blisters?)~4 (?:burn\S*|jal\S*|जल\S*)",
)
_STUCK = r"(?:stuck|lodged|atak\S*|atka|ph?an?s\S*|fa+n?s\S*|अटक\S*|फंस\S*|फस\S*)"
_THROAT = r"(?:throat|windpipe|gal[ae]|गल[ाे])"
_CHOKING = words(
    r"chok(?:e|es|ed|ing)(?! (?:me|him|her|us|(?:on|from|in)(?: the)?(?: thick| black)? (?:smoke|fumes|gas|dust)) )",
    rf"{_STUCK}~3 {_THROAT}|{_THROAT}~5 {_STUCK}",
    r"(?:khaa?n[ae]|khaa?te|eating|ate|खाना|खाने|खाते)~8 (?:dam|दम)~1 (?:ghut|घुट)\S*",
    r"(?:nig[ae]?l\S*|swallow\S*|निगल\S*)~6 (?:ro|bol|khaa?n?s|saa?ns|रो|बोल|खांस|सांस)~2 <no>",
    r"(?:swallow\S*|eating|ate)~8 (?:cant|cannot|not|unable to)~1 (?:cry|crying|cough\S*|speak\S*|talk\S*|breath\S*)",
)
_CHILD = words(
    r"baby|child|kid|toddler|son|daughter|infant|newborn|bac+h+\S*|bet[aei]|munn[ai]|shishu|बच्च\S*|बेट[ाेी]|मुन्न[ाी]|शिशु|नवजात"
)
_NUMBER_WORD = r"(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|ek|do|teen|char|chaa?r|paa?nch|chh?[ae]h?|saa?t|aa?th|nau|das|gyarah"
_NUMBER_WORD += r"|एक|दो|तीन|चार|पांच|छह|सात|आठ|नौ|दस|ग्यारह)"
_MONTHS = r"(?:months?|mahin\S*|maheen\S*|weeks?|hafte|महीन\S*|हफ्ते|माह)"
_UNDER_ONE = words(
    rf"(?:[1-9]|1[01]|{_NUMBER_WORD}) {_MONTHS} (?:old|k[aei]|का|की|के)",
    rf"(?<!years )(?:baby|infant|bacha|bachcha|बच्चा)~2 (?:[1-9]|1[01]|{_NUMBER_WORD}) {_MONTHS}|(?<!years )(?:[1-9]|1[01]|{_NUMBER_WORD}) {_MONTHS} (?:baby|infant)",
    r"infant|newborn|new born|navjaa?t|नवजात|(?:under|less than|not yet) (?:1|one)(?: year)?",
)
_OVER_ONE = words(
    r"(?:[1-9]\d?|" + _NUMBER_WORD + r") (?:years?|yrs?|saal|sal|साल|वर्ष)|toddler|(?:1[2-9]|[2-9]\d) " + _MONTHS,
)
# As an answer to "under 1 year old?": "she is 8 months", "no, she is 3".
_MONTHS_ONLY = words(rf"(?:[1-9]|1[01]|{_NUMBER_WORD}) {_MONTHS}")
_BY_ACCIDENT = words(
    r"galti se|by mistake|mistaken\S*|accident\S*|by accident|thinking it was|thought it was|samajh(?: ?kar| ke)|गलती से|समझ ?कर"
)
_SMALL_CHILD = words(
    r"(?:my |our |the |a )?(?:baby|toddler|child|kid|bac+h+\S*|munn[ai]|बच्च\S*|मुन्न[ाी]|शिशु)|(?:chh?ot[aei]|छोट[ाेी]) (?:bhai|behen|bahan|bet[aei]|भाई|बहन|बेट[ाेी])|(?:little|small|younger) (?:son|daughter|boy|girl|brother|sister)"
    r"|(?:[1-9]|one|two|three|four|five|ek|do|teen|char) (?:year|yr|saal|sal|साल)\S*(?: old| k[aei]| का| की| के)?"
)
_BREED = r"(?:pit ?bull|german shepherd|rottweiler|labrador|bulldog|street puppy)"
_ANIMAL_EN = r"(?:dogs?|pupp(?:y|ies)|cats?|kittens?|monkeys?|rats?|mouse|bats?|cows?|pigs?|horses?|camels?|donkeys?|jackals?|fox|animals?)"
_ANIMAL_HI = (
    r"(?:kutt\S*|kut[aei]|bill?[ai]|billi\S*|bandar\S*|chuh\S*|chamgadar\S*|gaay|suar|ghod\S*|gadh\S*|siyaar|lomdi|jaa?nwar\S*|dog|cat|monkey"
    r"|कुत्त\S*|बिल्ल\S*|बंदर\S*|चूह\S*|चमगादड़\S*|गाय|सुअर|घोड़\S*|गध\S*|सियार|लोमड़ी|जानवर\S*)"
)
_BITE = words(
    rf"{_ANIMAL_EN}~3 (?:bit|bitten|bites?|biting|scratched|scratch(?:es)?|clawed)(?! (?:my|the|our|his|her|a) (?:shoes?|bag|sofa|toy|bone|phone|slippers?|another|other))",
    rf"(?:bitten|scratched|clawed|bit) by~3 {_ANIMAL_EN}|bites? (?:from|of)~2 {_ANIMAL_EN}",
    rf"{_ANIMAL_HI} (?:ne|ने)~5 (?:kaa?t\S*|noch\S*|daa?nt|panj[ae]|kharo?n?ch\S*|काट\S*|नोच\S*|दांत|पंज[ाे]|खरोंच\S*)",
    rf"{_ANIMAL_HI} (?:k[aei]|का|के|की)~2 (?:kaa?t\S*|daa?nt|panj[ae]|kharo?n?ch\S*|काट\S*|दांत|पंज[ाे]|खरोंच\S*)",
)
_FOOD_IN_THROAT = words(FOOD_IN_THROAT)
_CHEMICAL_ON_SKIN = words(CHEMICAL_ON_SKIN)
_CHEMICAL_IN_EYE = words(CHEMICAL_IN_EYE)
_THREAT = words(
    r"(?:will|going to|gonna|wants? to|threat\S*|might)~2 (?:throw|pour|put|splash|attack)|threat\S*|dhamk\S*|धमक\S*",
    r"(?:phe[nk]*|dal|daal) (?:de)?(?:ga|gi|ge|nge|unga)|phe[nk]*(?:ne|ega|enge)|(?:फेंक|डाल) ?(?:ने|दे(?:गा|गी|ंगे)|ेगा|ेंगे)",
)
_SPILLED = words(r"fell|spill\S*|splash\S*|leak\S*|by mistake|accident\S*|gir\S*|chhalk\S*|galti|गिर\S*|छलक\S*|गलती")
_THROWN = words(
    r"throw\S*|threw|poured|attack\S*|on purpose|phe[nk]+\S*|gira (?:di|de)\S*|daal (?:di|de)\S*|फेंक\S*|गिरा (?:दि|दे)\S*|डाल (?:दि|दे)\S*|हमल\S*"
    r"|(?:by|from)~1 (?:my|a|some|his|her)"
)
_HEAT = words(HEAT_STROKE, HEAT_AND_CONFUSED, HOT_AND_CONFUSED)
_NOSE = r"(?:nose|nostrils?|naa?k|नाक)"
_NOSEBLEED = words(
    rf"nose ?bleed\S*|nakseer|naksir|नकसीर|{_NOSE}~4 (?:blood|bleed\S*|khoo+n|khun|खून)|(?:blood|bleed\S*|khoo+n|khun|खून)~5 {_NOSE}"
)
_NOT_ONLY_THE_NOSE = words(
    r"mouth|ears?|eyes?|vomit\S*|cough\S*|muu?n?h|kaan|aa?nkh\S*|ulti|मुंह|कान|आंख\S*|उल्टी|pregnan\S*|garbh\S*|गर्भ\S*|broken|tooti|टूट\S*"
)
_ASTHMA = words(ASTHMA)
_ASTHMA_ATTACK = words(ASTHMA_ATTACK, rf"{ASTHMA}~6 (?:worse|bad|trouble|wheez\S*|breath\S*|saa?ns|सांस|bigad\S*|बिगड़\S*)|(?:wheez\S*|breath\S*|saa?ns|सांस)~6 {ASTHMA}")
_ASTHMA_FIT = words(rf"{ASTHMA} (?:ka|का)~1 (?:daura|दौरा)")
_PART = r"(?:fingers?|hand|toes?|ears?|thumb|nose|arm|leg|foot|ungli\S*|haa?th|pair|angoo?tha|kaan|naa?k|उंगली\S*|हाथ|पैर|अंगूठा|कान|नाक)"
_CUT_OFF = words(
    rf"(?:cut|chopped|torn|ripped|bitten|bit|sliced|came|come) off~2 {_PART}|{_PART} (?:\S+ ){{0,3}}off(?! (?:the|my|his|her) )",
    rf"(?:machine|मशीन)~4 {_PART} (?:kat|कट)\S*",
    rf"{_PART}~4 (?:alag|अलग)|(?:severed|amputated)~1 {_PART}|{_PART}~2 severed",
)
_BABY = words(r"baby|babys|newborn|new born|infant|navjaa?t|shishu|नवजात|शिशु")
# In Hindi "bachcha" is a baby or a child. These two signs are about a small one.
_SMALL_ONE = r"(?:baby|bac+h+\S*|bach?c+h+\S*|बच्च\S*)"
_SMALL_ONE_IS_ILL = words(
    rf"{_SMALL_ONE}~4 (?:peshaa?b|पेशाब)~1 <no>",
    rf"{_SMALL_ONE}~2 (?:ro\S*|रो\S*) (?:band|बंद) <no>~5 {FEVER}|{_SMALL_ONE}~4 {FEVER}~5 (?:ro\S*|रो\S*) (?:band|बंद) <no>",
)
_UNBORN = words(r"kick\S*|womb|belly|pregnan\S*|garbh\S*|pet (?:mein|me)|गर्भ\S*|पेट में")
_BABY_IS_ILL = words(FEVER, r"<no>~2 (?:urine|pee|peed|peshab)|(?:not|hasnt|no)~2 (?:urine|pee\S*|urinat\S*|wet nappy)")
_ADULT = words(
    r"father|mother|dad|mom|mum|husband|wife|uncle|aunt\S*|grand\S+|friend|man|woman|papa|mummy|pati|patni|dada|dadi|nana|nani|chach[ai]|पापा|मम्मी|पिता|मां|पति|पत्नी|दाद[ाी]|नान[ाी]|चाच[ाी]"
)
_I = words(r"i|ive|me|maine|mai?n|mujh\S*|मैंने|मैं|मुझ\S*")
_BITE_IN_OTHER_WORDS = words(
    rf"(?:{_ANIMAL_EN}|{_ANIMAL_HI}|{_BREED})~5 (?:nipp?(?:ed|s)?|snapped at|attacked|sank its|(?:daa?nt|दांत)~1 (?:gad|gaad|laga|maa?r|गड़|गाड़|लगा|मार)\S*|kaa?t (?:li|kha)\S*)",
    r"(?:kutt\S*|bill?i|bandar\S*|कुत्त\S*|बिल्ली|बंदर\S*) (?:ne|ने)~3 (?:hamla|attack|हमला)",
    rf"(?:nipped|attacked|bitten|bit)~1 by~4 (?:{_ANIMAL_EN}|{_BREED})",
)
_SPOILED_FOOD = words(r"food poison\S*|फूड पॉइज\S*")
_DIABETES = words(DIABETES)
_HIGH_SUGAR = words(HIGH_SUGAR)
# Blood from a place where nobody can press.
_OPENING = r"(?:mouth|nose|ears?|vagina|private parts?|bottom|anus|muu?n?h|naa?k|kaan|मुंह|नाक|कान)"
_BLOOD = r"(?:blood|bleed\S*|khoo+n|khun|खून|ब्लड)"
_BLOOD_WORD = words(_BLOOD)
_BLEEDS_INSIDE = words(
    r"black vomit|vomit\S*~2 black|(?:kaali|kali|काली) (?:ulti|उल्टी)",
    rf"{_BLOOD}~5 (?:from|out of|in|through)~2 {_OPENING}|{_OPENING}~3 {_BLOOD}",
    rf"(?:vomit\S*|cough\S*|spit\S*|throw\S* up|threw up|ulti|khaa?ns\S*|उल्टी|खांस\S*)~5 {_BLOOD}|{_BLOOD}~2 (?:vomit|ulti|उल्टी)",
    rf"{_BLOOD}~4 (?:stool|poop|potty|urine|pee|पेशाब|मल)|(?:stool|poop|potty|urine|pee|peshab|पेशाब)~3 {_BLOOD}",
    r"pregnan\S*|garbh\S*|abortion|miscarr\S*|periods?|delivery|(?:gave|given|giving|after) birth|childbirth|janam|जन्म|गर्भ\S*|डिलीवरी|माहवारी",
)
# An object in an eye: nobody may press there either.
_IN_THE_EYE = words(
    r"(?:in|inside|into)~1 (?:my |his |her |the |one |left |right )*eyes?|aa?nkh (?:mein|me|main)|आंख में"
)
# "Kaat liya" after an insect is a sting, not a cut to press on.
_STING = words(r"(?:madh?u?makkh?i\S*|bees?|wasps?|hornets?|tataiy\S*|barr|bichh?oo?|मधुमक्ख\S*|ततैय\S*|बिच्छू)")
# Swelling in pregnancy may be something else than an allergy, unless a trigger or the throat is named.
_PREGNANT = words(r"pregnan\S*|garbh\S*|गर्भ\S*|प्रेग्नेंट")
_ALLERGY_NAMED = words(
    r"allerg\S*|एलर्जी|stung|sting|bees?|wasp|madh?u?makkh?i\S*|मधुमक्ख\S*|ate|eating|kha\S*|खा\S*|medicine|tablet|injection|dawa\S*|दवा\S*"
    r"|throat|tongue|gal[ae]|jeebh|गल[ाे]|जीभ|hives|rash|daa?ne|दाने"
)
# "Bijli gir gayi" is lightning. The electricity guide ("do not touch the person") is for a live wire.
_LIGHTNING = words(r"(?:bijli|बिजली) (?:gir|गिर)\S*|lightning")
_LIVE_WIRE = words(r"current|karant|taa?r|wires?|khamb\S*|pole|switch|करंट|तार|खंभ\S*|स्विच")
_OUTER_WOUND = words(
    r"cuts?|wounds?|gash|(?:hand|arm|leg|foot|finger|knee|thigh|wrist|scalp|forehead|shoulder|back)s?|haa?th|pair|ungli\S*|ghaa?v|zakhm|chot"
    r"|हाथ|पैर|उंगली\S*|घाव|जख्म|चोट"
)
_HEAD_HIT = words(
    r"(?:sir|sar|matha|mathe|सिर|सर|माथे) (?:par|pe|पर|पे)~1 (?:ee?nt|patthar|pathar|balla|ball|gamla|pankha|fan|darwaza|ईंट|पत्थर|बल्ला|गमला|पंखा|दरवाजा)~2 (?:gir|lag|laga|गिर|लग|लगा)",
    r"(?:fell|fallen|fall|landed|dropped)~2 on~1 (?:his |her |my |the )?head",
    r"(?:sir|sar|maa?th[ae]|सिर|माथ[ाे])~4 (?:takra|टकरा)\S*|(?:takra|टकरा)\S*~3 (?:sir|sar|सिर)",
    r"(?:hit|hits|banged|bumped|hurt|injur\S*|knocked|bang)~2 (?:my|his|her|their|the) (?:head|forehead|skull)|head injur\S*",
    r"(?:sir|sar|maa?the|सिर|माथे) (?:par|pe|mein|me|पर|पे|में)~3 (?:chot|lag|चोट|लग)\S*",
)
# Said about something else. Removed before looking for a guide. The danger rules still read the whole message, so
# the urgency stays.
_LOOK_ALIKE = words(
    # bites
    r"hot ?dog\S*(?:~3 bites?)?|cat ?walk|bite to eat|bark(?:s|ing)? (?:is )?worse than~2 bite|(?:sapn[ae]|dream|movie|film|सपन[ाे]|फिल्म)~4 (?:dog|cat|kutt\S*|bandar|कुत्त\S*|बंदर)(?:~4 (?:bit\S*|kaa?t\S*|काट\S*))?",
    # skin care and food
    r"(?:hyaluronic|salicylic|glycolic|lactic|citric|folic|uric|amino) acid|chemical peel",
    # choking
    r"chok(?:e|es|ed|ing) (?:up|back|on (?:my|his|her) (?:words|tears))|(?:drain|pipe|sink|road|traffic|nala|nali|नाली|पाइप)~3 chok\S*",
    r"chok\S*~3 (?:drain|pipe|sink|carburettor|match|final|exam|interview)|(?:match|final|exam|interview)~4 chok\S*",
    r"(?:words?|baat|shabd|बात|शब्द)~3 (?:throat|gal[ae]|गल[ाे])~3 (?:stuck|atak\S*|अटक\S*|ph?an?s\S*|फंस\S*)|(?:fish|dog|cat) (?:choked|choking)",
    # burn
    r"burn(?:s|t|ed|ing)? (?:calories|fat|out|bridges|cd|dvd|money|the (?:toast|food|rice|roti))|heart ?burn|sun ?burn\S*|burning (?:question|desire|smell)",
    r"(?:dil|jee|seena|दिल)~1 jal\S*|(?:sabz[ie]|sabji|roti|khana|chawal|doodh|सब्जी|रोटी|खाना|चावल|दूध)~2 (?:jal|जल)\S*|(?:mirchi?|मिर्च\S*)~5 (?:jal|जल)\S*",
    r"(?:paise|pocket|jeb|पैसे|जेब)~3 (?:jal|जल|burn)\S*",
    # seizure and stroke
    r"stroke of~1 \S+|किस्मत~3 स्ट्रोक|(?:golf|brush|swimming|tennis|back|breast|key|pen|final|master) ?strokes?|strokes?~2 (?:brush|paint\S*|swim\S*|engine)",
    r"(?:police|bank|court|officers?|government|customs)~3 seiz\S*|seiz\S*~3 (?:assets|car|goods|property|account|vehicle|opportunity|the day|drugs)",
    r"(?:minister|officer|inspector|neta|mantri|manager|मंत्री|अफसर|नेता)\S*~4 (?:daur[ae]|दौर[ाे])\S*(?:~2 (?:par|पर|pad|aa)\S*)?|(?:daur[ae]|दौर[ाे])~2 (?:minister|mantri|मंत्री)",
    r"fits? (?:me|him|her|well|perfectly|the)|(?:laugh\S*|hans\S*)~2 fits?|fits? of (?:laughter|giggles)",
    # poisoning
    r"poison(?:ous)? (?:ivy|relationship|people|person|friend\S*|plant\S*|tree\S*|mushroom\S*)|(?:zeher|jeher|जहर) (?:lagta|lagti|jais[aei]|ugal\S*|लगता|जैस[ाेी])|(?:song|film|movie|book)~2 poison",
    # snakebite
    r"snakes? and ladders?|(?:saa?np|सांप)~2 (?:seedhi|सीढ़ी)|snake~2 (?:game|charmer|plant|movie|dream|tattoo)|(?:sapn[ae]|dream\S*|movie|film|serial|सपन[ाे]|फिल्म)~6 (?:snake|saa?np|naag|cobra|सांप|नाग)\S*(?:~4 (?:bit\S*|kaa?t\S*|काट\S*))?",
    r"(?:snake|saa?np|सांप)~4 (?:zoo|video|photo|picture|movie|film|dream|फोटो|वीडियो)",
    # electricity and gas
    r"(?:bijli|electricity|light|बिजली)~2 (?:bill|बिल)~4 (?:shock\S*|jhatk\S*|झटक\S*|current)|(?:shock\S*|jhatk\S*|झटक\S*)~5 (?:bijli|electricity|light|बिजली)~2 (?:bill|बिल)|current (?:affairs|account|job|situation|location|address)",
    r"(?:headphone|earphone|charger|phone|hdmi|usb|lan|internet|wifi)~1 (?:wire|cable|taar)\S*(?:~3 (?:fell|fallen|broke\S*|toot\S*|gir\S*))?|electri\S* (?:performance|atmosphere)",
    r"(?:acidity|pet|stomach|tummy|digest\S*|baby|पेट|एसिडिटी)~4 (?:gas|गैस)(?:~3 (?:leak\S*|bu|smell\S*|badbu|बदबू|dard))?|(?:gas|गैस)~3 (?:acidity|pet|stomach|tummy|पेट|एसिडिटी)|(?:paper|exam|photo|data|news|secret)~2 (?:leak\S*|लीक\S*)",
    r"(?:gas|गैस)~2 (?:book\S*|subsidy|price|connection|delivery|refill|सब्सिडी|बुक\S*)|(?:khatam|empty|खत्म)~2 cylinder|(?:gas|cylinder|गैस|सिलेंडर)~2 (?:khatam|empty|खत्म)",
    # drowning
    r"(?:drown\S*|doo?b\S*|dub\S*|डूब\S*)~3 (?:debt|loans?|work|emi|emis|homework|assignments|emails|karz\S*|kaam|yaad\S*|kitaab\S*|soch\S*|pyaa?r|love|sorrow|कर्ज\S*|काम|याद\S*|प्यार|सोच\S*)",
    r"(?:debt|loans?|work|emi|homework|assignments|emails|karz\S*|kaam|yaad\S*|kitaab\S*|soch\S*|pyaa?r|love|कर्ज\S*|काम|याद\S*|प्यार|सोच\S*)~2 (?:mein|me|main|में)~2 (?:drown\S*|doo?b\S*|dub\S*|डूब\S*)",
    r"(?:suraj|sun|sooraj|सूरज|paise|paisa|money|business|company|ship|phone|mobile|पैसे|पैसा|फोन|मोबाइल)~3 (?:doo?b|dub|sank|drown|fell|gir|डूब|गिर)\S*(?:~3 (?:water|paa?ni|pool|toilet|पानी))?",
    # heart
    r"heart ?(?:break|broken|breaking|warming)|(?:broke|breaks|broken|stole|melts?|won)~2 heart|heart~2 (?:broke|breaks|broken|melts?|emoji)|(?:nearly|almost|gave)~2 heart attack|heart attack~3 (?:movie|film|song|prank|joke|price|bill)",
    r"(?:price|bill|prank|surprise|movie|film|exam|result|marks|bhaav|daam|बिल|दाम|रिजल्ट)~6 heart attack|(?:breakup|ex|pyaa?r|ishq|judai|ब्रेकअप|प्यार)~6 (?:dil|heart|दिल)~2 (?:dard|pain|hurts?|दर्द)|(?:dil|heart|दिल)~2 (?:dard|pain|दर्द)~4 (?:breakup|ex|pyaa?r|song|gaana|ब्रेकअप|प्यार|गाना)",
    r"treasure chest|chest of drawers|chest (?:workout|exercise|day|press)|(?:gym|workout)~4 chest(?:~2 (?:pain|sore))?",
    # allergy
    r"allergic to (?:mondays?|work|studying|people|maths?|exams?|him|her|you|waking)|(?:padhai|kaam|subah|पढ़ाई|काम) se allergy",
    r"(?:face|cheeks?|eyes?|lips?|aa?nkh\S*|chehra|chehre)~4 (?:swell\S*|swollen|sooj\S*|suj\S*|puffy|सूज\S*)~4 (?:crying|sleep\S*|ro|rone|neend|dentist|tooth\S*|रोने|नींद)|(?:crying|rone|ro ro|रोने|dentist|tooth\S*)~6 (?:swell\S*|swollen|sooj\S*|suj\S*|puffy|सूज\S*)",
    r"gala~2 (?:kharab|baith|khush)\S*",
    # head and sugar
    r"head over heels|(?:over|above) (?:my|his|her) head|head (?:office|boy|girl|phones?|master)|hit the head(?:lines)?|(?:sir|sar|सिर)~2 (?:kha|khapa|dard|खा|दर्द)\S*|banging my head (?:against|on)~3 (?:wall|code|bug|homework)",
    r"(?:sugar|cheeni|शुगर|चीनी)~3 (?:less|kam|low|कम)~3 (?:chai|tea|coffee|recipe|cake|diet|चाय|कॉफी)|(?:chai|tea|coffee|cake|चाय|कॉफी)~4 (?:sugar|cheeni|शुगर|चीनी)~2 (?:less|kam|low|कम)|low sugar (?:diet|biscuits?|recipe|food|snacks?|drinks?)|sugar (?:prices?|mill|cane|rush|crash)",
)


def hints(message: str) -> frozenset[Hint]:
    """Everything this one message says about a guide."""
    text = rules.cleaned(message)
    text = f" {' '.join(_LOOK_ALIKE.sub(' ', text).split())} "
    signs = rules.danger_signs(text)
    found: set[Hint] = {_BY_SIGN[sign] for sign in signs if sign in _BY_SIGN}
    swallowed = {"swallowed object", "not breathing"} <= set(signs)
    if _CHOKING.search(text) or _FOOD_IN_THROAT.search(text) or swallowed:
        found.add(_choking(text))
    if _BURN.search(text):
        found.add("burn")
    if _HEAD_HIT.search(text):
        found.add("head_injury")
    if {"poisoning", "overdose"} & set(signs) and not _SPOILED_FOOD.search(text):
        # An adult may have done it on purpose. Then it is unclear, and there is no guide.
        if _BY_ACCIDENT.search(text) or _SMALL_CHILD.search(text):
            found.add("poisoning")
    if _BITE.search(text) or _BITE_IN_OTHER_WORDS.search(text):
        found.add("animal_bite")
    if SNAKE_NEAR.search(text):
        found.add("snake_near")  # so that "it bit me" is understood later
    if _ONLY_THE_HEAD.search(text):
        found.add("head")  # the answer to "where?"
    if NOT_AWAKE.search(text) and not _A_WISH.search(text):
        found.add("not_awake")
    if _BREATH_IS_HARD.search(text):
        found.add("breath_is_hard")
    if _DIABETES.search(text):
        found.add("diabetes")
    if _SMALL_WATER.search(text):
        found.discard("drowning")
    found |= _new_guides(text, set(signs))
    if _ASTHMA_FIT.search(text):
        found.discard("seizure")
    if _LIGHTNING.search(text) and not _LIVE_WIRE.search(text):
        found.discard("electric_shock")
    if _PREGNANT.search(text) and not _ALLERGY_NAMED.search(text):
        found.discard("severe_allergy")
    sting_only = _STING.search(text) and not _BLOOD_WORD.search(text)
    if sting_only or _IN_THE_EYE.search(text) or _BLEEDS_INSIDE.search(text) and not _OUTER_WOUND.search(text):
        found.add("bleeds_inside")
    if _HIGH_SUGAR.search(text):
        found.add("high_sugar")
    return frozenset(found)


def _new_guides(text: str, signs: set[str]) -> set[Hint]:
    """The guides of 24 December 2026, and the facts that they need later."""
    found: set[Hint] = set()
    if not _THREAT.search(text):
        if _CHEMICAL_ON_SKIN.search(text):
            found.add("chemical_burn")
        if _CHEMICAL_IN_EYE.search(text):
            found.add("chemical_eye")
    if _HEAT.search(text):
        found.add("heatstroke")
    if _NOSEBLEED.search(text) and not _NOT_ONLY_THE_NOSE.search(text):
        found.add("nosebleed")
    if _ASTHMA.search(text):
        found.add("has_asthma")
        if _ASTHMA_ATTACK.search(text):
            found.add("asthma_attack")
    if "amputation or crush" in signs and _CUT_OFF.search(text):
        found.add("severed_part")
    is_baby = (_BABY.search(text) or _UNDER_ONE.search(text)) and not _UNBORN.search(text)
    if not _OVER_ONE.search(text) and ("very ill baby" in signs and not _UNBORN.search(text) or is_baby and _BABY_IS_ILL.search(text) or _SMALL_ONE_IS_ILL.search(text)):
        found.add("ill_baby")
    if "swallowed object" in signs and (_CHILD.search(text) or not _ADULT.search(text)):
        found.add("swallowed_object")
        if _UNDER_ONE.search(text):
            found.add("age_under_one")
        elif _OVER_ONE.search(text) or _I.search(text) and not _CHILD.search(text):
            found.add("age_over_one")
    return found


def chokes_on_an_object(found: frozenset[Hint], signs: Iterable[str]) -> frozenset[Hint]:
    """ "He swallowed a magnet", and later "he cannot breathe": the choking guide for the right age."""
    if "swallowed_object" not in found or not _NO_AIR & set(signs) or found & {"choking", "choking_baby", "choking_child"}:
        return found
    if "age_under_one" in found:
        return found | {"choking_baby"}
    return found | ({"choking"} if "age_over_one" in found else {"choking_child"})


def spilled_by_accident(message: str) -> bool:
    """ "Acid fell on my hand" is no attack. If it is not clear, it counts as one."""
    text = rules.cleaned(message)
    return bool(_SPILLED.search(text)) and not (_THROWN.search(text) or _THREAT.search(text))


def _choking(text: str) -> Hint:
    if _UNDER_ONE.search(text):
        return "choking_baby"
    if _CHILD.search(text) and not _OVER_ONE.search(text):
        return "choking_child"
    return "choking"


_ONLY_THE_HEAD = words(r"(?<=^ )(?:(?:on|in|at|to) )?(?:his |her |my |the |uske |uska |mere )?(?:head|sir|sar)(?: (?:par|pe|mein))?(?= $)|(?<=^ )(?:उसके |मेरे )?सिर(?: (?:पर|पे|में))?(?= $)")
# A child in a bucket must be lifted out at once, and water in a house is a flood: no "do not go into the water".
_SMALL_WATER = words(
    r"bucket|bath ?tub|tub|bath|balti|baalti|drum|bathroom|toilet|बाल्टी|टब|ड्रम|बाथरूम",
    r"(?:water|flood)~3 (?:entering|filling|rising|coming)~4 (?:house|home|room)|(?:ghar|kamre|घर|कमरे) (?:mein|me|में) (?:paa?ni|baa?dh|पानी|बाढ़)",
)
# Clear words about somebody's body. "She stopped answering" may only be about a phone.
NOT_AWAKE = words(
    r"unconscious|(?:not|isnt|wont|doesnt|didnt|cant|cannot|never)~1 (?:wake|waking|woke)(?: \S+)? up|(?:not|isnt|stopped) breathing|no pulse|collapsed|fainted",
    r"(?:is|was|found~4|hes|shes) hanging(?= (?:from|by|himself|herself|in|on|with) | $)|(?:pankh\S*|rassi|phanda|fande|phande|पंखे|रस्सी|फंदे)~2 (?:(?:latak|लटक) (?:<raha>|<gone>)|latk[aei]|लटक[ाीे])(?! (?:hu|hun|hoon|हूं) )",
    r"(?:he|she|brother|sister|friend|son|daughter|wife|husband) (?:has |just )?jumped (?:from|off|out of)|(?:shot|stabbed) (?:himself|herself)",
    r"(?:chhat|building|pul|khidki|छत|बिल्डिंग|पुल|खिड़की) (?:se|से)~2 (?:kood|kud|कूद) (?:<gone>|ga\S*|ग\S*)|(?:khud ko|खुद को) (?:goli|गोली) (?:maa?r|मार)~1 (?:li|ली)",
    r"(?:he|she) hanged (?:himself|herself)|(?:usne|bhai ne|behen ne|bete ne|beti ne|उसने|भाई ने|बहन ने|बेटे ने|बेटी ने)~2 (?:phaa?nsi|fansi|faansi|फांसी)~1 (?:laga|लगा)~1 (?:li|ली)",
    r"behosh\S*|(?:uth|jaa?g) (?:hi |bhi )?<no> (?:<raha>|<gone>|rahe)|(?:saa?ns) (?:bhi )?<no>~1 (?:le|aa|chal)\S*|nabz~2 <no>",
    r"बेहोश\S*|(?:उठ|जाग) (?:ही |भी )?नहीं (?:रह\S*|पा)|सांस (?:भी )?नहीं~1 (?:ले|आ|चल)\S*|नब्ज~2 नहीं",
)
# In Hindi these words mean "no breath" and also "cannot get enough air".
_BREATH_IS_HARD = words(r"(?:saa?ns|सांस) (?:bhi |भी )?<no>~1 (?:aa\S*|le paa?\S*|आ\S*|ले पा\S*)")
_A_WISH = words(r"want\S*|wish\S*|hop(?:e|es|ing)|prays?|chaah?t\S*|chaht\S*|kaash|चाहत\S*|काश")


def from_later_signs(signs: Iterable[str]) -> frozenset[Hint]:
    """The guide for a sign that two messages show together, such as "a snake" and "it bit me"."""
    return frozenset(_BY_SIGN[sign] for sign in signs if sign in ("snakebite", "electric shock"))


# "She is 3 years old" is about the patient. "My baby is crying" may be about somebody else.
_IS_SMALL = words(
    r"(?:he|she|hes|shes|it)(?: is)?~2 (?:[1-9]|one|two|three|four|five|six) (?:years?|yrs?|months?)|(?:he|she) is (?:a |my |only a |just a )?(?:baby|toddler|small child)",
    r"(?:woh|wo|vo|वह|वो)~2 (?:[1-9]|ek|do|teen|char|paa?nch|एक|दो|तीन|चार|पांच) (?:saal|sal|mahin\S*|साल|महीन\S*)",
)


def poison_by_accident(signs: Iterable[str], message: str) -> bool:
    """Earlier messages named a poison, and this one says that it was an accident, or that "she is 3 years old"."""
    text = rules.cleaned(message)
    return bool({"poisoning", "overdose"} & set(signs) and (_BY_ACCIDENT.search(text) or _IS_SMALL.search(text)))


def with_age(before: frozenset[Hint], message: str, under_one: str | None) -> frozenset[Hint]:
    """A choking child: the answer to "under 1 year old?", or an age in a later message."""
    text = rules.cleaned(message)
    if _OUTER_WOUND.search(text):
        before -= {"bleeds_inside"}  # a wound to press on
    if "choking_child" not in before:
        return before
    if under_one == "yes" or _UNDER_ONE.search(text) or _MONTHS_ONLY.search(text):
        return before - {"choking_child"} | {"choking_baby"}
    if _OVER_ONE.search(text) or under_one == "no":
        return before - {"choking_child"} | {"choking"}
    return before


def _the_right_one(guides: set[Hint], signs: set[str], found: set[Hint]) -> set[Hint]:
    """Pairs where Krishna or the texts say which guide fits."""
    if "has_asthma" in found and "not breathing" in signs:
        guides = guides | {"asthma_attack"}
    if "not_awake" in found and "breath_is_hard" in found and "asthma_attack" in guides:
        pass  # with asthma, "saans nahi aa rahi" means "cannot get air". "Unconscious" is a sign that does not fit
    elif "not_awake" in found:
        guides = guides - {"asthma_attack", "ill_baby", "heatstroke"}  # first check breathing
    if "chemical_burn" in guides:
        guides = guides - {"burn", "chemical_eye"}  # core.py adds the step for the eye
    if "head_injury" in guides:
        guides = guides - {"nosebleed"}
    if "snakebite" in guides:
        guides = guides - {"animal_bite"}  # "animal bite, by a snake": washing and a doctor today are the steps for a dog
    if "severed_part" in guides:
        guides = guides - {"animal_bite"}
    if guides & {"choking", "choking_baby"}:
        guides = guides - {"swallowed_object"}
    if "drowning" in guides:
        guides = guides - {"seizure"}
    return guides - {"ill_baby"} if len(guides) > 1 else guides


def choose(found: Iterable[Hint], signs: Iterable[str], who: Who) -> ReplyKey | None:
    guides = set(found) - (NOT_A_GUIDE - {"diabetes"})
    signs = set(signs) - {"bleeding", rules.CALL_FOR_HELP}
    if "choking_child" in guides:
        return None  # another guide would need the age
    if "low blood sugar" in signs and "diabetes" in guides:
        guides.add("low_sugar")
    if "high_sugar" in guides:
        guides -= {"low_sugar", "high_sugar"}  # never give sugar to somebody whose sugar is high
    guides.discard("diabetes")
    guides = _the_right_one(guides, signs, set(found))
    if wins := guides & _WINS:
        guides = {"gas_leak"} if "gas_leak" in wins else wins
    if len(guides) != 1:
        return None
    guide = guides.pop()
    if guide not in _ALWAYS and not signs <= _FITS_WITH[guide]:
        return None
    if who == "self" and guide in _ONLY_FOR_HELPERS and "fallen electric wire" not in signs:
        return None
    return guide
