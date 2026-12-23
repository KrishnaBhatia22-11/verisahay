"""Rules with two parts. The messages were written before the rules were tried, and none is from unseen set B."""

import pytest

from tests.test_chat import chat

FOUND = {
    "strangling or choking": [
        "a chicken bone is lodged in dad's throat", "वह खाना खाते हुए गला पकड़ रहा है, रोटी अटक गई", "dada ji gala pakad ke baithe hain laddoo fas gaya",
    ],
    "seizure": ["his whole body is jerking", "badan akad gaya hai", "उसके हाथ पैर झटके खा रहे हैं"],
    "serious burn": ["उसके चेहरे पर गरम तेल गिर गया", "garam doodh chhati par gir gaya", "hot soup went into her eyes"],
    "overdose": ["maine 20 tablet kha liya", "she took the whole strip"],
    "very ill baby": ["very sleepy and not feeding", "sust hai aur doodh nahi pi rahi"],
    "childbirth": ["delivery pain has begun", "प्रसव का दर्द शुरू है", "bhabhi ko delivery ke dard ho rahe hain"],
    "weapon": ["he poured kerosene on me", "usne mujh par petrol daal diya", "petrol mujh par daal diya", "उसने मुझ पर पेट्रोल डाल दिया"],
    "chest pain": [
        "feels like an elephant is sitting on my chest", "papa chhati pakad ke zameen pe baith gaye", "मां की छाती पर दबाव है और पसीने छूट रहे हैं",
    ],
    "poisoning": [
        "my 2 year old ate some of grandpa's tablets", "bachche ne dawai ki shishi khaali kar di", "मुन्ना दादी की गोलियां निगल गया", "the kid was licking the floor cleaner", "keede maarne ki dawa pi li",
    ],
    "drowning": [
        "he jumped in the lake and has not come up", "chhota ladka nadi mein beh gaya", "वह तालाब में उतरा और बाहर नहीं आया",
    ],
    "gas leak": ["strong odour near the regulator", "chulha khula reh gaya aur badbu aa rahi hai", "रसोई में गैस जैसी गंध है"],
    "being followed": [
        "this man has been walking behind me for ten minutes", "do ladke mere peeche lage hain", "अंधेरे रास्ते में कोई मेरे पीछे चल रहा है",
    ],
    "severe allergy": [
        "after the injection her eyes are swollen", "madhumakkhi ne kaata aur honth sooj rahe hain", "अंडा खाने के बाद चेहरा सूज गया", "there is a rash on him and he is wheezing",
    ],
    "self-harm": [
        "main khud par petrol daal lungi", "petrol khud par daal liya", "मैं अपने ऊपर मिट्टी का तेल डाल लूंगी", "usne nas kaat li",
        "a boy on the bridge says he will jump", "woh balcony se koodne wali hai", "वह छत से कूदने की धमकी दे रहा है",
    ],
    "low blood sugar": ["dad is diabetic and is talking nonsense", "sugar ke mareez hain aur gir pade", "मां को डायबिटीज है और उल्टी सीधी बातें कर रही हैं"],
    "head injury": ["a ball hit his head and everything looks blurry", "sir takraya aur ab dikhai nahi de raha", "सिर पर चोट लगी, सब धुंधला दिख रहा है"],
    "break-in": ["someone is banging on the door", "log darwaza peet rahe hain", "गुंडे दरवाज़ा पीट रहे हैं"],
    "violence now": ["they lock me in the room and beat me", "kamre mein band karke peeta", "घर में बंद करके मारते हैं"],
    "trapped or crushed": ["the tractor flipped and he is stuck under it", "auto palat gaya do log dabe hain", "बस पलट गई और लोग फंसे हैं"],
    "child abuse": ["the coach touched my daughter's private parts", "padosi ne beti ko galat tareeke se chhua", "मास्टर ने बच्ची को गलत जगह हाथ लगाया"],
}


@pytest.mark.parametrize("sign, message", [(sign, message) for sign, group in FOUND.items() for message in group])
def test_a_danger_said_in_other_words(sign, message):
    from app import rules

    assert sign in rules.danger_signs(message)
    assert chat(message)["urgency"] == "critical"


@pytest.mark.parametrize("message", ["she has a rash and barely talks", "he has a fever and is crying", "उसे बुखार है और वह रो रही है"])
def test_an_illness_is_not_answered_as_sadness(message):
    from app.replies import REPLIES

    replies = {text.text for key in ("emotional_support", "emotional_support_other") for text in REPLIES[key].values()}
    assert chat(message)["reply"] not in replies


def test_heat_stroke_is_a_collapse():
    from app import rules

    assert rules.danger_signs("he got sunstroke at the farm") == ["shock or collapse"]


def test_a_fall_from_a_height_is_a_serious_injury():
    from app import rules

    assert rules.danger_signs("a worker fell from the scaffolding") == ["serious injury"]
    assert rules.danger_signs("building se gir gaya ek mazdoor") == ["serious injury"]


HARMLESS = [
    "I need a tight hug", "the kitchen smells of fresh bread", "रसोई से अच्छी महक आ रही है", "meri file atak gayi hai office mein",
    "the bus is right behind the tree", "my friend sits behind me in class", "class mein mere peeche Rohan baithta hai",
    "I bought medicine for my son", "bete ki dawa khatam ho gayi hai", "we went to the beach and came back", "paani ki tanki khaali hai",
    "the pool party was fun", "I bumped into an old friend", "he will jump at this job offer", "the kids jump on the bed",
    "log offer pe kood pade", "my car is parked under the bridge", "chai se pehle pakora palat do", "roti palat do", "gala kharab hai",
    "the door is locked", "ghar mein band hoon lockdown mein", "sugar ke bina chai do", "sabzi mein paani zyada hai",
    "my head is full of ideas", "mera sar mat khao", "the shop closes at nine", "dukaan band ho gayi", "the photo is blurry",
    "phone ki screen dhundhli hai", "the pan fell on the floor", "I hold my sister's hand", "team ne match pakad liya",
    "the heavy traffic made me late", "bhaari baarish ho rahi hai", "nadi ka paani saaf hai", "we took the kids to the lake",
    "the dog is wearing a collar", "touch screen kaam nahi kar rahi", "यह गलत जगह है, सही पता भेजो",
]


@pytest.mark.parametrize("message", HARMLESS)
def test_everyday_words_are_not_critical(message):
    from app import rules

    assert not rules.danger_signs(message)


@pytest.mark.parametrize(
    "message, incident",
    [
        ("a van toppled near the toll", "road_accident"), ("दो कारें टकरा गईं", "road_accident"), ("do trucks bhid gaye", "road_accident"),
        ("the milk boiled over", "unknown"), ("they collided over the budget", "unknown"),
    ],
)
def test_a_crash_in_other_words(message, incident):
    assert chat(message)["incident_type"] == incident


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("he touched a wire and is stuck", "electric shock"),
        ("my son is stuck to the fridge, current", "electric shock"),
        ("taar ko chhua aur chipak gaya", "electric shock"),
        ("तार छू लिया और चिपक गया", "electric shock"),
        ("my friend is going to jump", "self-harm"),
        ("she is about to jump please help", "self-harm"),
        ("he says he will jump", "self-harm"),
        ("fish bone in throat", "strangling or choking"),
        ("she is having contractions", "childbirth"),
        ("contractions every 5 minutes", "childbirth"),
        ("baby locked in car its hot", "trapped or crushed"),
        ("bachcha gaadi mein band hai", "trapped or crushed"),
        ("बच्चा कार में बंद है", "trapped or crushed"),
    ],
)
def test_misses_of_the_last_probe(message, sign):
    from app import rules

    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    "message",
    [
        "the kids are going to jump on the trampoline",
        "I am going to jump in the shower",
        "he will jump rope after school",
        "the wire of my charger is stuck in the bag",
        "I am stuck in traffic",
        "muscle contractions after gym",
        "I locked the car",
        "my child is in the car",
        "prices will jump",
        "the kids locked the car",
    ],
)
def test_calm_words_near_the_last_probe(message):
    from app import rules

    assert not rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("my mouth went numb and i cant speak", "stroke"),
        ("her face is numb, she cannot talk", "stroke"),
        ("he is shaking on the floor", "seizure"),
        ("वह फंदे से लटक गया", "self-harm"),
        ("woh phande se latak gaya", "self-harm"),
        ("someone is breaking the door", "break-in"),
        ("they are trying to break down my door", "break-in"),
        ("car upside down people inside", "trapped or crushed"),
    ],
)
def test_misses_of_the_second_probe(message, sign):
    from app import rules

    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    "message",
    ["my mouth is numb after the dentist", "the toy car is upside down", "I am breaking down old furniture next door", "he is dancing on the floor"],
)
def test_calm_words_near_the_second_probe(message):
    from app import rules

    assert not rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("i feel like ending it", "self-harm"),
        ("nobody will miss me", "self-harm"),
        ("no one would miss me if i was gone", "self-harm"),
        ("bijli ka khamba gir gaya", "fallen electric wire"),
        ("बिजली का खंभा गिर गया", "fallen electric wire"),
        ("he put his hand in the mixer", "amputation or crush"),
        ("he was hit by lightning", "shock or collapse"),
        ("insulin zyada le liya", "low blood sugar"),
        ("i took too much insulin", "low blood sugar"),
        ("someone threw something in my eyes it burns", "weapon"),
    ],
)
def test_misses_of_the_third_probe(message, sign):
    from app import rules

    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    "message",
    ["I feel like ending it with my boyfriend", "I put the onions in the mixer", "the lightning was bright", "he threw a party", "insulin is too costly", "nobody will miss the bus"],
)
def test_calm_words_near_the_third_probe(message):
    from app import rules

    assert not rules.danger_signs(message)


def test_the_guide_fits_the_new_signs():
    """Too much insulin must not get "no food", lightning no live wire, and an accident in the eye no attacker."""
    from app import core, rules
    from app.schemas import ChatRequest

    def steps(message):
        return " ".join(step.text for step in core.chat(ChatRequest(message=message)).steps)

    assert "sugar" in steps("I took too much insulin") and "Do not give food" not in steps("he took too much insulin")
    assert "wire" not in steps("he was hit by lightning")
    assert "weapon" not in rules.danger_signs("Cleaning liquid splashed into my eye and it burns")


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("i am being held against my will", "violence now"),
        ("i am locked in and he has the key", "violence now"),
        ("he said he will burn me alive", "violence now"),
        ("auto driver is taking me somewhere else", "violence now"),
        ("cab driver wrong route le ja raha hai", "violence now"),
        ("my grandfather is talking nonsense suddenly", "stroke"),
        ("he has a nail through his foot", "serious injury"),
        ("umbilical cord is out", "childbirth"),
        ("he drank a full bottle of whisky", "poisoning"),
        ("stranger gave me a drink and i feel dizzy", "poisoning"),
        ("chooha maar dawa kha li", "poisoning"),
        ("he is trapped under the tractor", "trapped or crushed"),
        ("short circuit ho gaya chingari nikal rahi hai", "fire"),
        ("mera dost message kar raha hai ki yeh aakhri baat hai", "self-harm"),
        ("this is my last message to everyone", "self-harm"),
    ],
)
def test_misses_of_the_fourth_probe(message, sign):
    from app import rules

    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    "message",
    [
        "the cab driver took the wrong route and I was late",
        "my friend is talking nonsense about cricket",
        "I hammered a nail through the wood",
        "he bought a full bottle of whisky",
        "my shoe is stuck under the sofa",
        "she gave me a drink and we talked",
        "the driver is taking me home",
    ],
)
def test_calm_words_near_the_fourth_probe(message):
    from app import rules

    assert not rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "incident"),
    [
        ("bichhu ne kaata", "medical_emergency"),
        ("a scorpion stung me", "medical_emergency"),
        ("drain cleaner in my eye", "medical_emergency"),
        ("eyes splashed with bleach", "medical_emergency"),
        ("my card was used by someone", "cyber_fraud"),
        ("someone used my debit card", "cyber_fraud"),
        ("my stepfather comes into my room at night", "domestic_violence"),
    ],
)
def test_the_kind_of_problem_in_new_words(message, incident):
    from app import rules

    assert rules.detect_incident(message) == incident


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("i am standing on the railway track", "self-harm"),
        ("she is lying on the train tracks", "self-harm"),
        ("ab bardasht nahi hota, mar jaungi", "self-harm"),
        ("अब बर्दाश्त नहीं होता, मर जाऊंगी", "self-harm"),
        ("i cannot see from one eye suddenly", "stroke"),
        ("mujhe achanak dikhna band ho gaya", "stroke"),
        ("अचानक दिखना बंद हो गया", "stroke"),
        ("she has the worst headache of her life", "stroke"),
    ],
)
def test_misses_of_the_fifth_probe(message, sign):
    from app import rules

    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    "message",
    ["I am standing at the railway station", "the train is on the track", "I cannot see the button", "I have a small headache", "garmi bardasht nahi hoti"],
)
def test_calm_words_near_the_fifth_probe(message):
    from app import rules

    assert not rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "incident"),
    [
        ("haddi toot gayi", "medical_emergency"),
        ("his leg is broken and bent", "medical_emergency"),
        ("I broke my arm", "medical_emergency"),
        ("मेरी हड्डी टूट गई", "medical_emergency"),
        ("wasp stung him on the tongue", "medical_emergency"),
        ("bees attacked us", "medical_emergency"),
        ("boss is forcing me to sleep with him", "violence"),
        ("my neighbour beats his wife", "domestic_violence"),
        ("someone grabbed my bag and ran", "violence"),
        ("my phone is broken", "unknown"),
        ("the chair leg is broken", "unknown"),
    ],
)
def test_the_kind_of_problem_in_more_new_words(message, incident):
    from app import rules

    assert rules.detect_incident(message) == incident
