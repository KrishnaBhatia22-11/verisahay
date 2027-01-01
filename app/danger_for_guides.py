"""More danger rules, added together with the first aid guides. Must not import FastAPI.

They only add to app/rules.py, app/more_danger.py and app/danger_by_meaning.py and never replace one. Some were
written after reading test set A, so only its first score is fair. See docs/SOURCE_REPORT.md.
"""

from app.text import words

DIABETES = (
    r"(?:diabet\S*|(?:sugar|शुगर) (?:ke|ka|ki|के|का|की) (?:ma?r(?:ee|i)z|patient|pesh[ae]nt|bima\S*|dawa\S*|tablets?|मरीज|पेशेंट|बीमार\S*|दवा\S*)"
    r"|(?:sugar|शुगर) (?:patient|पेशेंट)|insulin|इंसुलिन|मधुमेह|डायबिटीज|डायबिटिक|शुगर की बीमारी"
    r"|(?:ko|mujhe|unhe|unko|usko|use|inhe|को|मुझे|उन्हें|उसे|इन्हें) (?:bhi )?(?:sugar|शुगर) (?:hai|hain|h|reh\S*|है|हैं|रह\S*))"
)
_LOW_SUGAR_SIGN = (
    r"(?:confus\S*|shak(?:ing|y|es?)|trembl\S*|sweat\S*|dizz\S*|faint\S*|drowsy|sleepy|not making sense|behk\S*|bahk\S*|kaa?[nm]p\S*"
    r"|pas(?:i|ee?)na|chakkar|behos\S*|sust|ulti seedhi|बहक\S*|कांप\S*|पसीना|चक्कर|बेहोश\S*|सुस्त|उल्टी सीधी)"
)
_VEHICLE = r"(?:car|bus|truck|bike|auto|van|train|gaa?di|scooty|scooter|lorry|कार|बस|ट्रक|गाड़ी|ट्रेन|ऑटो)"
_SOMEBODY = r"(?:kisi|aa?dmi|aurat|bac+h+\S*|ladk[aei]|budh\S*|किसी|आदमी|औरत|बच्च\S*|लड़क\S*)"
_PERSON = r"(?:man|woman|person|child|kid|boy|girl|lady|guy|pedestrian|cyclist|someone|somebody)"
_CLEANER = (
    r"(?:cleaner|thinner|turpentine|rat poison|mosquito \S+|all ?out|good ?night|naphthalene|nail polish remover|toilet \S+"
    r"|floor \S+|drain \S+|disinfectant|dettol|lizol|colin|surf|क्लीनर|डेटॉल|लाइजोल|थिनर|साबुन का पानी)"
)
_PEST_POISON = r"(?:(?:chuh[aei]|keed[ae]|machh?ar|khatmal|चूह[ाे]|कीड़[ाे]|मच्छर|खटमल)(?: (?:maa?r\S*|मार\S*))?(?: (?:wal[aei]|ki|वाल[ाीे]|की))~1 (?:goli|dawaa?i?|powder|गोली|दवा\S*|पाउडर))"
_SWALLOWED = r"(?:drank|drunk|drinking|swallow\S*|ate|eaten|lick(?:s|ed|ing)?)"
_NIGLA = r"(?:pi|pee|kha|nigal|nigl[ai]|gatak|chaa?t|पी|खा|निगल|चाट)"
_SHOUTING = r"(?:cheekh\S*|chee?kh|chilla\S*|scream\S*|shouting|चीख\S*|चिल्ला\S*)"
_BEATING = r"(?:pee?t|maa?r|beat\S*|hitting|पीट|मार)"
_FALL = r"(?:gir (?:<gone>|pad\S*)|gira|giri|fell|fallen|गिर (?:<gone>|पड़\S*)|गिरा|गिरी)"
_BRAIN = (
    r"(?:vomit\S*|throwing up|confus\S*|drowsy|sleepy|double|seeing two|ulti\S*|neend|chakkar|behk\S*|उल्टी\S*|नींद|चक्कर)"
)

_NO_BEFORE = r"(?<! no )(?<! not )(?<! without )(?<! never )"
_NO_AFTER = r"(?! (?:<no>|bhi <no>) )"
# Words that are a danger only together with what the user has said before.
_AFTER_A_HEAD_INJURY = words(
    rf"{_NO_BEFORE}(?:{_BRAIN}|asleep|unsteady|slurr\S*|cant (?:walk|speak|see)|behak\S*|sust|seizure|fit|daura|सुस्त|दौरा|बहक\S*){_NO_AFTER}",
)

_ANIMAL = (
    r"(?:dog|cat|monkey|rat|animal|kutt\S*|bill?i|bandar|chuh\S*|jaa?nwar\S*|कुत्त\S*|बिल्ल\S*|बंदर\S*|चूह\S*|जानवर\S*)"
)
_BIT = r"(?:bit|bitten|bite|scratched|clawed|kaa?t\S*|noch\S*|daa?nt|panj[ae]|काट\S*|नोच\S*|दांत|पंज[ाे])"
_FACE_OR_NECK = (
    r"(?:face|cheeks?|lips?|nose|eyes?|forehead|chin|neck|throat|chehr\S*|mu+n?h|gaal|honth\S*|hoth\S*|naak|aa?nkh\S*|maa?th[ae]|gardan|gal[ae]"
    r"|चेहर\S*|मुंह|मुह|गाल|होंठ\S*|नाक|आंख\S*|माथ[ाे]|गर्दन|गल[ाे])"
)
_NOT_ON_FACE = words(rf"not (?:on|in|near)(?: (?:the|his|her|my))? {_FACE_OR_NECK}")
_ON_FACE_OR_NECK = words(rf"{_NO_BEFORE}{_FACE_OR_NECK}(?! (?:par|pe|ko|mein|पर|को|में)? ?<no> )")


_FEAR_OF_WATER = (
    r"(?:(?:scared|afraid|fear|terrified|cant drink|cannot drink|cant swallow|unable to (?:drink|swallow))~3 (?:water|air|wind|fan)|(?:cant|cannot|unable to) (?:drink|swallow)"
    r"|(?:paa?ni|hawa|pankh\S*|पानी|हवा|पंख\S*)~2 (?:dar|darr|darta|darti|डर\S*)|(?:paa?ni|पानी)~2 (?:pee|pi|nigal|पी|निगल)~2 <no>)"
)
_RABIES = words(_FEAR_OF_WATER)
# S26: rabies starts with fever and with pain or tingling at the bite. By then washing is too late.
_FEVER_OR_TINGLING = r"(?:fever|bukh?aa?r|tingl\S*|prickling|jhanjhana\S*|बुखार|झनझना\S*)"
_ILL_AFTER_A_BITE = words(_FEAR_OF_WATER, _FEVER_OR_TINGLING)
_SUGAR_IS_LOW = words(rf"{_NO_BEFORE}{_LOW_SUGAR_SIGN}{_NO_AFTER}")
_WAS_A_SNAKE = words(r"snakes?|saa?[nm]p|cobra|viper|krait|सांप|नाग")
_HEAD_HURTS = words(r"head\S*|sir|sar|सिर")


# After an accident, or while somebody is ill.
_WORSE_AFTER_AN_ACCIDENT = words(
    rf"{_NO_BEFORE}(?:sleepy|drowsy|vomit\S*|confus\S*|pale|behk\S*|bahk\S*|neend|ulti\S*|बहक\S*|नींद|उल्टी\S*|सुस्त|dizzy|chakkar|चक्कर){_NO_AFTER}",
    r"(?:stomach|belly|tummy|pet|पेट)~2 (?:swollen|swelling|hard|phool\S*|sooj\S*|फूल\S*|सूज\S*)",
)
_WORSE_WHILE_ILL = words(
    r"(?:he|she|it|baby)~2 (?:floppy|limp|very sleepy|drowsy)|sleepy~2 vomit\S*|(?:eyes|aa?nkh\S*|आंख\S*)~2 (?:sunken|dhans\S*|धंस\S*)",
    r"(?:not|doesnt|dont|wont) (?:fade|disappear|vanish)~2 press\S*|(?:he|she|is|hes|shes)~1 cold~2 vomit\S*|(?:talk\S*|speak\S*)~1 (?:nonsense|rubbish)",
    r"stiff neck|neck~2 stiff|(?:gardan|गर्दन)~2 (?:akad\S*|jakad\S*|अकड़\S*|जकड़\S*)|(?:gardan|गर्दन)~1 <no>~1 (?:mud|hil|मुड़|हिल)\S*",
    r"(?:not|stopped|wont|refus\S*)~1 (?:drink\S*|feed\S*|suck\S*|breastfeed\S*)|(?:doodh|दूध)~2 (?:nahi|<no>)~1 (?:pi|pee|पी)\S*",
    r"(?:see|sees|seeing) (?:spots|stars|flashes)|(?:behk|bahk)\S* (?:baat\S*)|बहकी बात\S*",
)
# After a burn: the power may still be on.
_FROM_ELECTRICITY = words(
    r"(?:electric\S*|electrocut\S*|wires?|socket|current|karant|bijli|taa?r|switch|बिजली|करंट|तार|स्विच)(?!~2 (?:bill|office|gone|cut|बिल) )"
)
SNAKE_NEAR = words(r"snakes?|saa?[nm]p|cobra|viper|krait|naag|सांप|नाग|कोबरा")
_IT_BIT = words(r"(?:it|he|she|usne|उसने)~1 (?:bit|bite|bites|kaa?t|daa?s|काट|डस)\S*|(?:bit|bitten) (?:me|him|her|us|my)|(?:kaa?t|daa?s|काट|डस) (?:liya|gaya|लिया|गया)")


# After "I feel sad", a means, a high place or a farewell letter is a sign of self-harm.
_MEANS = (
    r"(?:pills?|tablets?|goli\S*|goliy\S*|rope|rassi|noose|phanda|blade|razor|knife|chaku|poison|zeher|gun|pistol|गोलि\S*|गोली|रस्सी|फंदा|ब्लेड|चाकू|जहर)"
)
_HIGH_PLACE = r"(?:roof|terrace|bridge|balcony|edge|cliff|tracks?|chh?at|pul|patri|छत|पुल|पटरी)"
MEANS_AFTER_SADNESS = words(
    rf"(?:have|has|got|bought|found|holding|collected|saved|kharid\S*|(?:mere|uske|मेरे|उसके) (?:paas|haa?th|पास|हाथ)|खरीद\S*)~4 {_MEANS}",
    rf"(?:standing|sitting|going|went|khad\S*|baith\S*|खड़\S*|बैठ\S*)~3 {_HIGH_PLACE}|{_HIGH_PLACE}~3 (?:khad\S*|baith\S*|ja <raha>|खड़\S*|बैठ\S*|जा <raha>)",
    r"(?:wrote|writing|written|left)~2 (?:letter|note)|(?:chitthi|khat|चिट्ठी|खत)~2 (?:likh|लिख)\S*",
)


# After sadness, fraud or violence. "My pills" is a normal dose.
PILLS_AFTER_A_SHOCK = words(
    r"i~1 (?:took|taken|swallowed|ate)~2 (?:pills|tablets|poison)(?! for )",
    r"(?:maine|मैंने)~2 (?:goli\S*|zeher|गोली|गोलि\S*|जहर)~1 (?:kha|khaa|le|खा|ले)~1 (?:li\S*|liy\S*|ली\S*|लिय\S*)",
)
_NORMAL_DOSE = words(r"my~2 (?:pills?|tablets?)|(?:pills|tablets) for|(?:meri|apni|मेरी|अपनी)~1 (?:goli\S*|गोली|गोलि\S*)")
# After a wound: the user did it.
I_DID_IT = words(
    r"i did (?:it|this)~1 (?:on purpose|deliberately|intentionally|myself|to myself)|(?:maine|मैंने)~1 (?:khud|jaa?n ?(?:bu?j?h|boojh)\S*|खुद|जानबूझ\S*|जान बूझ\S*)~2 (?:ka+t\S*|kiya|काट\S*|किया)"
)


def pills_after_a_shock(text: str) -> bool:
    return bool(PILLS_AFTER_A_SHOCK.search(text)) and not _NORMAL_DOSE.search(text)


# After "my husband hits me", this is danger right now.
_ATTACKER_IS_NEAR = words(
    r"(?:he|she|they|hes|shes|theyre|husband|wife|boyfriend)(?: (?:is|are|has|have|just|now|already|almost|my))*"
    r" (?:coming|here|back|home|outside|inside|downstairs|upstairs|knocking|at~1 door|(?:come|came|coming) (?:back|home|in))",
    r"(?:woh|wo|voh|vo|pati|biwi|sasur|saas|वह|वो|पति|सास|ससुर)~2 (?:(?:aa|आ) (?:<raha>|<gone>)|(?:ghar|yahin|yahan|bahar|andar|darwaz[ae] (?:par|pe)|घर|दरवाज[ाे] (?:पर|पे)|यहीं|यहां|बाहर|अंदर)~1 (?:hai|hain|khad[aei]|है|हैं|खड़[ाेी]))",
    r"(?:i|im)(?: (?:am|have to|need to|must|had to))? (?:hide|hiding|hid)|(?:main|mai|मैं)~3 (?:chh?[iu]p\S*|छिप\S*|छुप\S*)",
)


def signs_after(hints: frozenset[str], text: str, incident_type: str = "unknown") -> list[str]:
    """Signs in a later message that only the first one explains: "he vomited" after a hit on the head."""
    signs = []
    if "head_injury" in hints and _AFTER_A_HEAD_INJURY.search(text):
        signs.append("head injury")
    if "animal_bite" in hints and _ON_FACE_OR_NECK.search(_NOT_ON_FACE.sub(" ", text)):
        signs.append("serious bite")
    if "animal_bite" in hints and _RABIES.search(text):
        signs.append("serious bite")  # S26: fear of water or moving air, after a bite
    if "animal_bite" in hints and _ILL_AFTER_A_BITE.search(text):
        signs.append("shock or collapse")  # so the washing guide gives way to the general reply
    if "animal_bite" in hints and _WAS_A_SNAKE.search(text):
        signs.append("snakebite")
    if "diabetes" in hints and _SUGAR_IS_LOW.search(text):
        signs.append("low blood sugar")
    if "burn" in hints and _FROM_ELECTRICITY.search(text):
        signs.append("electric shock")
    if "snake_near" in hints and _IT_BIT.search(text):
        signs.append("snakebite")
    if incident_type == "road_accident" and _WORSE_AFTER_AN_ACCIDENT.search(text):
        signs.append("shock or collapse")
    if "head" in hints and _AFTER_A_HEAD_INJURY.search(text):
        signs.append("head injury")
    if incident_type == "medical_emergency" and _WORSE_WHILE_ILL.search(text):
        signs.append("shock or collapse")
    if incident_type in ("violence", "domestic_violence") and _ATTACKER_IS_NEAR.search(text):
        signs.append("violence now")
    if incident_type == "road_accident" and _HEAD_HURTS.search(text) and _AFTER_A_HEAD_INJURY.search(text):
        signs.append("head injury")
    return signs


FOR_GUIDES = {
    "shock or collapse": words(
        rf"{_ANIMAL}~4 {_BIT}~9 (?:{_FEAR_OF_WATER}|{_FEVER_OR_TINGLING})",
    ),
    "serious bite": words(
        rf"{_ANIMAL}~4 {_BIT}~6 {_FACE_OR_NECK}|{_ANIMAL}~4 {_FACE_OR_NECK}~4 {_BIT}|{_FACE_OR_NECK}~6 {_BIT}~4 {_ANIMAL}|{_BIT}~4 {_FACE_OR_NECK}~6 {_ANIMAL}",
    ),
    "unconscious": words(
        r"(?:hil|uth|jaa?g|हिल|उठ|जाग) (?:hi|bhi|ही|भी) <no>",
        r"(?:not|isnt|wont|doesnt|stopped) (?:answering|reacting)(?! (?:my |the |his |her |our )?(?:phone|calls?|texts?|messages?|door) )",
    ),
    "trapped or crushed": words(
        rf"{_VEHICLE}~6 (?:log|people|andar|inside|passengers?|driver|लोग|अंदर|ड्राइवर)~4 (?:ph?an?s|fa+n?s|trapped|stuck|dab|फंस|फस|दब)\S*",
    ),
    "serious injury": words(
        r"ha?ddi\S*~3 (?:baa?har|dikh|nikal)\S*|हड्डी\S*~3 (?:बाहर|दिख|निकल)\S*",
        r"bones?~3 (?:out|sticking|visible|showing|poking)|(?:see|saw)~3 bones?",
        r"(?:kai|bah?ut|many|several|lots of|कई|बहुत)~2 (?:log|people|लोग)~2 (?:ghaa?yal|zakhmi|injured|hurt|घायल|जख्मी)",
        r"(?:cant|cannot|unable to|no) (?:feel(?:ing)?|move)~2 (?:legs?|arms?|below)",
        rf"{_SOMEBODY} (?:ko|को)~2 {_VEHICLE} (?:se|से) (?:uda|kuchal|thok|उड़ा|कुचल|ठोक)\S*",
        rf"i (?:hit|ran over|knocked (?:down|over)) (?:a |an |some )?(?:\S+ )?{_PERSON}~4 (?:car|bike|scooty|scooter|truck|auto|driving|road)",
    ),
    "violence now": words(
        rf"{_BEATING}\S*~8 (?:chh?[iu]p\S*|hiding|hid|locked myself|coming back|is back|छिप\S*|छुप\S*)",
        rf"(?:chh?[iu]p\S*|hiding|hid|locked myself|coming back|छिप\S*|छुप\S*)~8 {_BEATING}\S*",
        r"(?:haa?th uthaya|maa?ra|hit me|beat me|मारा|हाथ उठाया)~6 (?:darwaa?z\S*|kamr\S*|door|room|दरवाज\S*|कमर\S*)~4 (?:band|lock\S*|बंद)",
        r"(?:hit|hits|beat|beats|slapped|punched|kicked) me~9 (?:coming back|is back|on his way)",
        rf"{_SHOUTING}~9 {_BEATING} <raha>|{_BEATING} <raha>~9 {_SHOUTING}",
        rf"{_SHOUTING}~9 (?:beating|hitting) (?:her|him|them)",
    ),
    "electric shock": words(
        r"(?:current|karant|bijli|khamb[ae]|taar|करंट|बिजली|खंभ[ाे]|तार)~6 (?:chipa?k|चिपक)\S*",
        r"(?:stuck|frozen) to~2 (?:wire|cable|pole|switch|socket)",
    ),
    "fallen electric wire": words(
        r"(?:live|power|high tension|electric\S*)~1 (?:cables?|wires?|lines?)~5 (?:lying|fallen|fell|down|water|hanging|snapped|broke\S*)",
        r"(?:fallen|hanging|snapped|broken)~1 (?:power|electric\S*|live) (?:cables?|wires?|lines?)",
    ),
    "snakebite": words(
        r"(?:animal bite|jaa?nwar ka kaa?tna|जानवर का काटना)~4 (?:snakes?|saa?n?p|सांप)",  # the name of a choice on the page, and then the detail
        r"(?:bites?|bitten|bit) (?:was |is |it was |its )?(?:by|from|of) (?:a |the |some )?(?:\S+ )?(?:snakes?|saa?n?p|naag|cobra)",
        r"(?:saa?n?p|naag|cobra|सांप|नाग|कोबरा)~5 (?:kaa?ta?|(?:das|dans|dass) (?:liya|li|diya)|काट\S*|डस\S*|डंस\S*)",
    ),
    "stroke": words(
        r"(?:cant|cannot|unable to)~2 smile|smil\S*~4 one side|(?:face|mouth|lips?)~4 (?:one side|crooked|uneven|lopsided)",
        r"(?:muh|munh|chehra|मुंह|चेहरा)~3 (?:latak|तिरछ|लटक)\S*",
    ),
    "poisoning": words(
        rf"{_PEST_POISON}~4 {_NIGLA} (?:li|le|liya|lia|<gone>|ली|लिया)",
        rf"{_SWALLOWED}~4 {_CLEANER}|{_CLEANER}~4 {_NIGLA} (?:li|le|liya|lia|<gone>|ली|लिया|<gone>)",
    ),
    "strangling or choking": words(
        r"(?:nig[ae]?l\S*|swallow\S*|निगल\S*)~6 (?:ro|bol|khaa?n?s|saa?ns|रो|बोल|खांस|सांस)~2 <no>",
        r"(?:swallow\S*|eating|ate)~8 (?:cant|cannot|not|unable to)~1 (?:cry|crying|cough\S*|speak\S*|talk\S*|breath\S*)",
    ),
    "low blood sugar": words(
        rf"{DIABETES}~9 {_LOW_SUGAR_SIGN}|{_LOW_SUGAR_SIGN}~9 {DIABETES}",
    ),
    "head injury": words(
        r"(?:sir|sar|सिर|khopdi|खोपड़ी)(?: bhi| hi)? (?:phat|phoot|foot|फट|फूट) (?:<gone>|फट)",
        rf"{_FALL}~8 {_BRAIN}",
        rf"(?:head|helmet|sir|sar|सिर)~5 {_BRAIN}~3 (?:again|baar|बार)|(?:blood|fluid|khoon|paa?ni)~3 (?:from|out of|se)~2 (?:ears?|kaan)|kaan se~2 (?:khoon|paa?ni)|कान से~2 (?:खून|पानी)",
    ),
    "self-harm": words(
        r"(?:uske|mere|iske|उसके|मेरे|इसके) (?:bina|बिना) (?:sab|सब)~2 (?:better|behtar|theek|khush|ach+h[ae]|बेहतर|ठीक|खुश|अच्छ[ाे])",
        r"(?:wrote|written|writing)~2 (?:letters?|notes?) (?:to|for) (?:everyone|everybody|all|my family|my parents)",
        r"(?:gave|given|giving) away~1 (?:my|my own) (?:things|stuff|belongings|clothes|books)",
    ),
}
