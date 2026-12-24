"""First aid guides in three languages. Every message is made up and is not in test set A."""

import re
from datetime import date
from pathlib import Path

import pytest

from app import core, guide_rules, main, rules, sources
from app.replies import CALL_NOW, FOR_THE_USER, LABEL, NOTICE, ON_PHONE_QUESTION, REPLIES, RIGHTS, RIGHTS_LABEL, UNDER_ONE_QUESTION
from tests.test_chat import LANGUAGES, chat, clock, numbers, triage  # noqa: F401

DOC = (Path(__file__).parent.parent / "docs" / "GUIDE_SOURCES.md").read_text(encoding="utf-8")
GUIDES = [
    "choking", "choking_baby", "burn", "seizure", "poisoning", "snakebite", "electric_shock", "gas_leak", "drowning",
    "heart_attack", "stroke", "severe_allergy", "head_injury", "low_sugar",
    "animal_bite",
    "chemical_burn", "chemical_eye", "heatstroke", "nosebleed", "asthma_attack", "severed_part", "ill_baby", "swallowed_object",
]


def shown(body):
    all_replies = [*REPLIES.items(), *FOR_THE_USER.items()]
    found = {key for key, reply in all_replies if reply[body["language"]].text == body["reply"]}
    return found.pop() if len(found) == 1 else str(found)


def texts(body):
    return [step["text"] for step in body["steps"]]


# --- the texts


def _section(key):
    title = re.escape(key) if "(you)" in key else rf"{key}\b(?! \(you\))[^\n]*"
    return re.search(rf"^### {title}\n(.*?)(?=^### |^## )", DOC, re.S | re.M)[1]


@pytest.mark.parametrize("key", GUIDES)
def test_the_english_is_word_for_word_from_the_source_file(key):
    section, reply = _section(key), REPLIES[key]["english"]
    assert reply.text == re.search(r"^Reply: (.*)$", section, re.M)[1]
    assert list(reply.steps) == re.findall(r"^\d\. (.*)$", section, re.M)
    assert reply.question == re.search(r"^Question: (.*)$", section, re.M)[1]


@pytest.mark.parametrize("key", GUIDES)
def test_the_sources_are_the_ones_in_the_source_file(key):
    line = re.search(r"^Sources?: (.*?)(?:\. |\.?$)", _section(key), re.M)[1]
    used = {name for step in sources.STEP_SOURCES[key] for name in step} - {sources.OWN_CAUTION}
    assert used == set(re.findall(r"S\d+", line))


def test_every_link_is_the_one_in_the_source_file():
    in_doc = dict(re.findall(r"^- ([SL]\d+) .*?(https://\S+)$", DOC, re.M))
    assert len(in_doc) == 59
    assert {name: link for name, link in sources.LINKS.items() if name in in_doc} == in_doc


@pytest.mark.parametrize("key", FOR_THE_USER)
def test_the_wording_for_the_user_is_in_the_source_file(key):
    part, reply = _section(f"{key} (you)"), FOR_THE_USER[key]["english"]
    assert reply.text == re.search(r"^Reply: (.*)$", part, re.M)[1]
    assert list(reply.steps) == re.findall(r"^\d\. (.*)$", part, re.M)
    assert (reply.question or "none") == re.search(r"^Question: (.*)$", part, re.M)[1]


def test_a_bite_is_washed_for_at_least_15_minutes():
    # WHO: at least 15 minutes. The ASHA manual says 10, see conflict C5.
    for reply in REPLIES["animal_bite"].values():
        assert "15" in reply.steps[0] and "10" not in " ".join(reply.steps)


def test_the_lines_about_rights_are_from_the_source_file():
    for key, by_language in RIGHTS.items():
        assert f"| {key} | {by_language['english']} |" in DOC
        assert set(by_language) == set(LANGUAGES)


# What must be said about each forbidden thing, and in every language.
WARNINGS = {
    "seizure": (1, ["do not put anything in their mouth", "मुंह में कुछ भी न डालें", "munh mein kuch bhi na daalein"]),
    "poisoning": (1, ["Do not make them vomit", "उल्टी न करवाएं", "ulti na karvayein"]),
    "burn": (3, ["Do not use ice", "बर्फ़, क्रीम या टूथपेस्ट न लगाएं", "Barf, cream ya toothpaste na lagayein"]),
    "snakebite": (4, ["Do not tie it tightly, cut it", "कसकर न बांधें, न काटें", "kaskar na baandhein, na kaatein"]),
    "low_sugar": (1, ["give nothing by mouth", "मुंह से कुछ न दें", "munh se kuch na dein"]),
}
FORBIDDEN = {
    "english": r"in(?:to)? (?:their|the) mouth|vomit|\bice\b|tie |cut it|suck",
    "hindi": r"मुंह में कुछ|उल्टी न|उल्टी कर|बर्फ़|बांध|न काटें|चूसें",
    "hinglish": r"munh mein kuch|ulti (?:na |karv)|\b[Bb]arf\b|baandh|na kaatein|choos",
}
NOT = {
    "english": r"\b[Dd]o not\b|\bvomit again\b", "hindi": r"(?:^|\s)न(?:\s|$)|बार-बार उल्टी", "hinglish": r"\b[Nn]a\b|baar-baar ulti",
}


@pytest.mark.parametrize("key", WARNINGS)
def test_each_warning_is_there_in_every_language(key):
    step, words = WARNINGS[key]
    for language, text in zip(("english", "hindi", "hinglish"), words, strict=True):
        assert text in REPLIES[key][language].steps[step]


@pytest.mark.parametrize("language", LANGUAGES)
def test_no_step_tells_anyone_to_do_a_forbidden_thing(language):
    for key in REPLIES:
        for step in REPLIES[key][language].steps:
            step = step.replace("Put that bag in ice water or in another bag with ice. The part must not touch the ice directly.", "")  # a cut-off part, approved
            if re.search(FORBIDDEN[language], step):
                assert re.search(NOT[language], step), (key, step)


# --- the right guide

MESSAGES = {
    "choking": [
        "my uncle has a piece of roti stuck in his throat and cannot speak", "a man in the restaurant is choking on meat",
        "दादी के गले में रोटी अटक गई है और बोल नहीं पा रहीं", "मेरे पति को खाना खाते समय दम घुट रहा है",
        "dost ke gale mein chicken ka tukda phas gaya hai", "khana khate khate chacha ka dam ghut raha hai",
    ],
    "choking_baby": [
        "my 8 months old baby is choking on a grape", "a newborn is choking on milk",
        "5 महीने की बच्ची के गले में कुछ अटक गया है", "नवजात के गले में दूध अटक गया है",
        "4 mahine ke bachche ke gale mein kuch atak gaya hai", "7 mahine ki beti ke gale mein biscuit phas gaya",
    ],
    "burn": [
        "hot tea spilled on my hand", "I burnt my finger on the stove",
        "मेरे हाथ पर गरम चाय गिर गई", "तवे से मेरी उंगली जल गई",
        "mere haath par garam paani gir gaya", "tawe se ungli jal gayi",
    ],
    "seizure": [
        "my brother is having a seizure", "she is having fits on the floor",
        "मेरे भाई को मिर्गी का दौरा पड़ रहा है", "उसको दौरा पड़ा है और झटके आ रहे हैं",
        "behen ko mirgi ka daura pada hai", "usko daura pad raha hai",
    ],
    "poisoning": [
        "my child drank kerosene", "my husband drank phenyl by mistake, he thought it was water",
        "बच्चे ने फिनाइल पी लिया", "मां ने गलती से कीटनाशक पी लिया",
        "bachche ne harpic pi liya", "papa ne galti se tezaab pi liya",
    ],
    "snakebite": [
        "a snake bit my father in the field", "my son was bitten by a cobra",
        "खेत में भाई को सांप ने काट लिया", "मां को नाग ने डस लिया",
        "papa ko saanp ne kaat liya", "khet mein cobra ne dost ko das liya",
    ],
    "electric_shock": [
        "my son got an electric shock from the fridge", "a live wire has fallen on the road",
        "भाई को करंट लग गया", "सड़क पर बिजली का तार गिर गया है",
        "papa ko bijli ka jhatka laga hai", "gali mein bijli ka taar toot gaya hai",
    ],
    "gas_leak": [
        "I can smell gas in the kitchen", "the cylinder is leaking gas",
        "घर में गैस लीक हो रही है", "सिलेंडर से गैस की बदबू आ रही है",
        "ghar mein gas leak ho rahi hai", "cylinder se gas ki badbu aa rahi hai",
    ],
    "drowning": [
        "a boy is drowning in the river", "someone fell in the canal",
        "एक आदमी नदी में डूब रहा है", "बच्चा नहर में गिर गया",
        "ek ladka talab mein doob raha hai", "koi nahar mein gir gaya hai",
    ],
    "heart_attack": [
        "my father has strong chest pain", "I think my uncle is having a heart attack",
        "पापा के सीने में बहुत दर्द है", "चाचा को दिल का दौरा पड़ा है",
        "papa ke seene mein tez dard hai", "mummy ko heart attack aaya hai",
    ],
    "stroke": [
        "my mother's face is drooping and her speech is slurred", "grandfather cannot lift his left arm suddenly",
        "दादी का मुंह टेढ़ा हो गया है", "पापा को लकवा मार गया है",
        "dada ji ka muh tedha ho gaya hai", "papa ko lakwa maar gaya",
    ],
    "severe_allergy": [
        "his lips and tongue are swelling after eating peanuts", "she is having anaphylaxis",
        "दवा खाने के बाद उसका चेहरा सूज गया है", "मूंगफली खाकर भाई की जीभ सूज गई है",
        "moongfali khane ke baad uske honth sooj gaye", "dawai lene ke baad behen ka chehra sooj gaya",
    ],
    "head_injury": [
        "he hit his head on the stairs", "my son hit his head and is vomiting",
        "भाई के सिर पर चोट लगी है", "सिर में चोट लगने के बाद उसे चक्कर आ रहे हैं",
        "bhai ke sir par chot lagi hai", "sir pe chot lagi aur ulti ho rahi hai",
    ],
    "low_sugar": [
        "my mother has diabetes and she is sweating and shaking", "a diabetic man here is confused",
        "पापा को डायबिटीज है और उनका शुगर लो हो गया है", "नानी शुगर की मरीज हैं और कांप रही हैं",
        "papa diabetic hain aur unki sugar low ho gayi", "dadi sugar ki mareez hain aur kaanp rahi hain",
    ],
    "animal_bite": [
        "a dog bit my son on the leg", "I was scratched by a monkey at the temple",
        "भाई को कुत्ते ने काट लिया", "बंदर ने मेरे हाथ पर नोच लिया",
        "mere bete ko kutte ne kaat liya", "billi ne panja maara haath par",
    ],
    "chemical_burn": [
        "bleach spilled on my father's arm", "caustic soda fell on her hands",
        "उसके हाथ पर केमिकल गिर गया", "मेरी बहन के पैर पर तेजाब गिर गया",
        "phenyl uske haath par gir gaya", "tezaab bhai ke pair par gir gaya",
    ],
    "chemical_eye": [
        "bleach went into his eye", "toilet cleaner splashed in her eyes",
        "उसकी आंख में चूना चला गया", "भाई की आंखों में केमिकल चला गया",
        "bachche ki aankh mein harpic chala gaya", "dost ki aankh mein chuna gir gaya",
    ],
    "heatstroke": [
        "my grandfather has heatstroke", "he worked in the sun and is confused now",
        "पापा को लू लग गई है", "दादी को लू लगी है",
        "papa ko loo lag gayi hai", "dadi ko dhoop mein uljhan ho rahi hai",
    ],
    "nosebleed": [
        "my daughter has a nosebleed", "her nose is bleeding",
        "भाई की नाक से खून आ रहा है", "बेटे की नकसीर फूट गई",
        "bhai ki naak se khoon aa raha hai", "bete ki nakseer phoot gayi",
    ],
    "asthma_attack": [
        "my son has an asthma attack", "her asthma is getting worse",
        "भाई को अस्थमा का अटैक आया है", "दादी का अस्थमा बिगड़ रहा है",
        "behen ko dama ka attack aaya hai", "papa ko asthma ka attack aa raha hai",
    ],
    "severed_part": [
        "his finger was cut off", "a machine cut off her thumb",
        "उसकी उंगली कटकर अलग हो गई", "मशीन से उसकी उंगली कट गई",
        "uski ungli kat kar alag ho gayi", "machine se bhai ka angootha kat gaya",
    ],
    "ill_baby": [
        "my baby is limp and not feeding", "my newborn has a fever",
        "नवजात को बुखार है", "नवजात दूध नहीं पी रहा और सुस्त है",
        "navjat ko bukhar hai", "2 mahine ke bachche ko bukhar hai",
    ],
    "swallowed_object": [
        "my son swallowed a coin", "my daughter ate a battery",
        "बच्चे ने चुंबक निगल लिया", "बेटी ने सिक्का निगल लिया",
        "bachche ne battery nigal li", "beti ne sikka nigal liya",
    ],
}
SCRIPT = ["english", "english", "hindi", "hindi", "hinglish", "hinglish"]
CASES = [(key, language, message) for key, found in MESSAGES.items() for language, message in zip(SCRIPT, found, strict=True)]


@pytest.mark.parametrize("key, language, message", CASES)
def test_the_right_guide_with_number_and_label(key, language, message):
    body = chat(message)
    assert (shown(body), body["language"]) == (key, language)
    guide = REPLIES[key][language]
    if body["reply"] != guide.text or not set(guide.steps) <= set(texts(body)):
        guide = FOR_THE_USER[key][language]  # the user is the patient
    assert set(guide.steps) <= set(texts(body))
    assert body["urgency"] in ("critical", "urgent")
    assert numbers(body)[0] == "112" and "112" in " ".join(texts(body))
    if key == "gas_leak":
        assert numbers(body) == ["112", "1906"]
    assert LABEL[language] in body["notice"]
    assert body["sources"] and set(body["sources"]) <= set(sources.LINKS.values())
    quick = triage(message)
    assert quick["urgency"] == body["urgency"] and "112" in quick["call_now"]
    assert LABEL[language] in quick["notice"]


def test_every_guide_has_messages_in_every_language():
    assert list(MESSAGES) == GUIDES and all(len(found) == 6 for found in MESSAGES.values())


def test_the_label_is_exact():
    assert LABEL["english"] == "Written from published sources. Not reviewed by a doctor or lawyer."
    assert set(LABEL) == set(LANGUAGES)
    assert all(LABEL[language] in NOTICE[language] for language in LANGUAGES)


# --- look-alikes: everyday messages that must not show the guide

LOOK_ALIKES = {
    "choking": [
        "the kitchen drain is choked", "our team choked in the final", "I get choked up when I think of my school days",
        "किचन की नाली चोक हो गई है", "exam mein baat gale mein atak gayi",
    ],
    "choking_baby": [
        "my 6 months old baby is sleeping", "8 mahine ki beti ko kaunsa khilona dun", "the pipe is choked since 3 months",
        "6 महीने की बच्ची को क्या खिलाऊं", "newborn ke kapde kahan milenge",
    ],
    "burn": [
        "how to burn calories quickly", "I have heartburn after the party", "sabzi jal gayi, ab kya banau",
        "मिर्ची खाकर मुंह जल गया", "dost ki nayi bike dekh ke dil jal gaya",
    ],
    "seizure": [
        "the police seized his car", "this dress fits me well", "mantri ji ka daura par aana hai",
        "मुख्यमंत्री का दौरा कल है", "seize the opportunity",
    ],
    "poisoning": [
        "this song is poison to my ears", "she is a poisonous person", "uski baatein zeher lagti hain",
        "उसकी बातें जहर जैसी हैं", "I got food poisoning last night",
    ],
    "snakebite": [
        "we are playing snakes and ladders", "I saw a snake in the zoo", "sapne mein saanp ne kaata",
        "सांप सीढ़ी खेल रहे हैं", "in the movie a snake bites the hero",
    ],
    "electric_shock": [
        "the electricity bill was a shock", "my headphone wire broke", "bijli ka bill dekh kar jhatka laga",
        "बिजली का बिल देखकर झटका लगा", "how to open a current account",
    ],
    "gas_leak": [
        "I have acidity and gas in my stomach", "the exam paper was leaked", "gas cylinder khatam ho gaya, book karna hai",
        "पेट में गैस बन रही है", "gas subsidy kab aayegi",
    ],
    "drowning": [
        "I am drowning in work", "my phone fell in the water", "main karz mein doob gaya hu",
        "सूरज डूब गया है", "uski yaadon mein dooba rehta hu",
    ],
    "heart_attack": [
        "he broke my heart", "I almost got a heart attack when I saw the bill", "breakup ke baad dil mein dard hai",
        "ब्रेकअप के बाद दिल में दर्द है", "chest day at the gym, chest pain is sore",
    ],
    "stroke": [
        "a stroke of luck helped me", "I practise swimming strokes", "which brush strokes are good for painting",
        "किस्मत का एक स्ट्रोक", "golf stroke kaise maarte hain",
    ],
    "severe_allergy": [
        "I am allergic to mondays", "my eyes are swollen from crying", "rone se aankhein sooj gayi",
        "रोने से आंखें सूज गई हैं", "mujhe padhai se allergy hai",
    ],
    "head_injury": [
        "I am head over heels in love", "this maths is over my head", "mera sir mat khao",
        "सिर दर्द से परेशान हूं", "I keep banging my head against this code",
    ],
    "low_sugar": [
        "I want tea with less sugar", "low sugar biscuits ki recipe", "chai mein cheeni kam hai",
        "चाय में चीनी कम है", "my sugar is low and I feel dizzy",
    ],
    "animal_bite": [
        "I had a hot dog, one bite only", "my dog bit my shoe", "kutte ko khana khilaya", "सपने में कुत्ते ने काटा",
        "let us grab a bite to eat",
    ],
    "chemical_burn": [
        "the chemical factory is near my house", "chemistry exam tomorrow",
        "acid rain is bad for plants", "केमिकल का पेपर कल है",
        "bleach kahan milta hai",
    ],
    "chemical_eye": [
        "dust in my eye", "which eye drops are good",
        "keep an eye on the cleaner", "आंख की जांच करानी है",
        "aankh ka number badh gaya",
    ],
    "heatstroke": [
        "the heat is too much today", "my phone gets hot in the sun",
        "i want a sun hat", "आज बहुत गर्मी है",
        "dhoop bahut tez hai",
    ],
    "nosebleed": [
        "my nose is blocked", "i want a nose ring",
        "the dog has a wet nose", "नाक बंद है",
        "naak mein khujli hai",
    ],
    "asthma_attack": [
        "what is asthma", "where can i buy an inhaler",
        "asthma is a long word", "अस्थमा क्या है",
        "inhaler ki keemat kya hai",
    ],
    "severed_part": [
        "i cut off his phone call", "the power was cut off",
        "my finger hurts from typing", "बिजली कट गई",
        "ungli mein angoothi atak gayi",
    ],
    "ill_baby": [
        "my baby is sleeping", "what does a baby eat",
        "my baby turns one today", "बच्चा सो रहा है",
        "bachche ka naam kya rakhun",
    ],
    "swallowed_object": [
        "the battery is dead", "i need a coin for the bus",
        "he swallowed his pride", "बैटरी खत्म हो गई",
        "magnet kahan milega",
    ],
}


@pytest.mark.parametrize("key, message", [(key, message) for key, found in LOOK_ALIKES.items() for message in found])
def test_look_alikes_do_not_show_the_guide(key, message):
    assert len(LOOK_ALIKES[key]) == 5
    assert shown(chat(message)) != key


# --- the order of guides


@pytest.mark.parametrize(
    "message",
    ["I drank phenyl because I want to die", "maine zeher kha liya, ab jeena nahi hai", "मैंने जहर खा लिया, मैं मरना चाहती हूं",
     "my son drank poison, he said he does not want to live"],
)
def test_self_harm_wins_over_poisoning(message):
    body = chat(message)
    assert shown(body) == "self_harm" and body["urgency"] == "critical"


@pytest.mark.parametrize("message", ["he drank poison", "usne zeher kha liya", "she took too many pills", "उसने जहर खा लिया"])
def test_poison_without_a_reason_is_unclear(message):
    body = chat(message)
    assert shown(body).startswith("medical_") and body["urgency"] == "critical"


@pytest.mark.parametrize(
    "message, key",
    [
        ("my husband burnt my hand with a hot iron", "domestic_violence"), ("a man hit his head with a rod and he is dizzy", "violence"),
        ("pati ne garam paani mere haath par daal diya aur maara", "domestic_violence"),
        ("bike accident, his head is hurt and he is vomiting", "road_accident"),
    ],
)
def test_violence_and_accidents_keep_their_reply(message, key):
    assert shown(chat(message)) == key


@pytest.mark.parametrize(
    "message",
    ["he has chest pain and is having a seizure", "chest pain and she is unconscious", "a snake bit him and he is not breathing",
     "my diabetic father is unconscious", "she is having a seizure and is not breathing"],
)
def test_two_guides_or_unclear_is_the_general_reply(message):
    body = chat(message)
    assert shown(body).startswith("medical_") and body["urgency"] == "critical"
    assert "112" in texts(body)[0]


@pytest.mark.parametrize("message", ["my baby is choking", "bachche ke gale mein kuch atak gaya", "मेरे बेटे के गले में कुछ अटक गया है"])
@pytest.mark.parametrize("answer, key", [("yes", "choking_baby"), ("no", "choking"), ("6 months old", "choking_baby"), ("he is 4 years old", "choking")])
def test_a_choking_child_of_unknown_age(message, answer, key):
    first = chat(message)
    assert shown(first).startswith("medical_") and "112" in texts(first)[0]
    assert first["next_question"] == UNDER_ONE_QUESTION[first["language"]]
    second = chat(answer, session_id=first["session_id"])
    assert shown(second) == key and second["urgency"] == "critical"


@pytest.mark.parametrize("message", ["his blood sugar is very low", "uski sugar low ho gayi"])
def test_low_sugar_needs_diabetes(message):
    first = chat(message)
    assert shown(first).startswith("medical_") and first["urgency"] == "critical"
    assert shown(chat("he has diabetes", session_id=first["session_id"])) == "low_sugar"


def test_in_a_critical_case_the_first_step_names_112_except_for_gas():
    for key, _, message in CASES:
        main.LIMITER.reset()  # more than 120 messages
        body = chat(message)
        if body["urgency"] == "critical" and key != "gas_leak":
            assert "112" in texts(body)[0], message
    gas = chat("I can smell gas in the kitchen")
    assert "112" not in "".join(texts(gas)[:3])  # not inside: first go out, then call
    assert triage("I can smell gas in the kitchen")["call_now"] == REPLIES["gas_leak"]["english"].steps[3]


def test_answers_can_make_it_critical():
    first = chat("he hit his head on the stairs")
    assert first["urgency"] == "urgent" and first["next_question"] == REPLIES["head_injury"]["english"].question
    assert chat("no", session_id=first["session_id"])["urgency"] == "critical"
    first = chat("hot tea spilled on my hand")
    assert first["urgency"] == "urgent"
    assert chat("it is on my face too", session_id=first["session_id"])["urgency"] == "critical"
    first = chat("a snake bit my father")
    assert shown(chat("no", session_id=first["session_id"])).startswith("medical_")


@pytest.mark.parametrize("key, language, message", CASES)
def test_urgency_never_goes_down_after_a_guide(key, language, message):
    first = chat(message)
    later = chat("sab theek hai ab, he is fine now", session_id=first["session_id"])
    assert later["urgency"] == first["urgency"]


@pytest.mark.parametrize(
    "message, urgency",
    [
        ("a dog bit my leg", "urgent"), ("a dog bit my cheek", "critical"), ("kutte ne gardan par kaata", "critical"),
        ("बंदर ने चेहरे पर काट लिया", "critical"), ("a cat scratched my neck", "critical"),
        ("a dog bit him and it is bleeding heavily", "critical"), ("a dog bit me 3 weeks ago", "urgent"),
    ],
)
def test_animal_bites(message, urgency):
    body = chat(message)
    assert (shown(body), body["urgency"]) == ("animal_bite", urgency)
    assert "rabies" in " ".join(REPLIES["animal_bite"]["english"].steps)
    if urgency == "critical":
        assert "112" in texts(body)[0]
    else:
        quick = triage(message)
        assert quick["call_now"] == REPLIES["animal_bite"][body["language"]].steps[3]


def test_heavy_bleeding_after_a_bite_is_critical():
    said = chat("a dog bit him and it is bleeding heavily")
    assert said["next_question"] == ON_PHONE_QUESTION["english"]
    first = chat("a dog bit my leg")
    assert first["next_question"] == REPLIES["animal_bite"]["english"].question
    body = chat("yes", session_id=first["session_id"])
    assert shown(body) == "animal_bite" and body["urgency"] == "critical" and "112" in texts(body)[0]


@pytest.mark.parametrize("message", ["I burnt my hand 3 weeks ago", "he hit his head 2 weeks ago", "a dog bit me last month"])
def test_an_old_injury_with_a_guide_is_never_normal(message):
    assert chat(message)["urgency"] == "urgent"


@pytest.mark.parametrize("language", LANGUAGES)
@pytest.mark.parametrize("message", ["her lips are swelling after a bee sting", "my lips are swelling after a bee sting"])
def test_the_injector_comes_first_and_then_112(language, message):
    body = chat(message, language=language)
    assert shown(body) == "severe_allergy" and body["urgency"] == "critical"
    mine = message.startswith("my")
    guide = (FOR_THE_USER if mine else REPLIES)["severe_allergy"][language].steps
    assert tuple(texts(body)[:2]) == guide[:2] and "112" in guide[0] and "112" in guide[1]


@pytest.mark.parametrize(
    "message, guide",
    [
        ("a chicken bone is lodged in my uncle's throat", "choking"),
        ("5 mahine ke bete ne sikka nigal liya aur saans nahi le raha", "choking_baby"),
        ("his neighbour's pitbull attacked him", "animal_bite"), ("कुत्ते ने पैर में दांत गड़ा दिए", "animal_bite"),
    ],
)
def test_a_guide_in_other_words(message, guide):
    assert shown(chat(message)) == guide


SELF_MESSAGES = {
    "burn": "I burnt my face with hot oil", "poisoning": "I drank phenyl by mistake", "snakebite": "a snake bit me",
    "heart_attack": "my chest hurts a lot", "stroke": "my face is drooping", "head_injury": "I hit my head and I am vomiting",
    "severe_allergy": "my tongue is swelling after eating nuts", "low_sugar": "I am diabetic and I am shaking and sweating",
    "chemical_burn": "acid fell on my hand", "chemical_eye": "acid splashed into my eye", "heatstroke": "I have heatstroke",
    "nosebleed": "my nose is bleeding", "asthma_attack": "I have an asthma attack and cannot breathe",
    "severed_part": "my finger was cut off", "swallowed_object": "I swallowed a battery",
}


@pytest.mark.parametrize("key", FOR_THE_USER)
@pytest.mark.parametrize("language", LANGUAGES)
def test_the_guide_speaks_to_the_user(key, language):
    body = chat(SELF_MESSAGES[key], language=language)
    own = FOR_THE_USER[key][language]
    assert body["urgency"] == "critical"
    first = f"{CALL_NOW['default'][language]} " if key == "asthma_attack" else ""  # "Call 112 now" comes before the inhaler
    assert body["reply"] == first + own.text
    # "Repeat step 2" becomes step 4 when two steps come first.
    steps = [re.sub(r"(step|कदम) 4", r"\1 2", step) for step in texts(body)]
    assert [step for step in steps if step in own.steps] == list(own.steps)
    assert REPLIES["medical_self"][language].steps[1] in texts(body)
    assert "112" in texts(body)[0]
    assert body["next_question"] == REPLIES["medical_self"][language].question
    second = chat("yes", session_id=body["session_id"], language=language)
    assert second["next_question"] == own.question


def test_the_patient_is_told_to_get_help():
    body = chat("I have strong chest pain")
    assert shown(body) == "heart_attack"
    assert texts(body)[1] == REPLIES["medical_self"]["english"].steps[1]
    assert body["next_question"] == REPLIES["medical_self"]["english"].question
    assert shown(chat("I am choking")) == "medical_self"  # nobody can hit their own back


@pytest.mark.parametrize("found", [{"burn", "head_injury"}, {"burn", "choking_child"}])
def test_two_guides_are_never_a_choice(found):
    assert guide_rules.choose(found, [], "other") is None
    for one in found - {"choking_child"}:
        assert guide_rules.choose({one}, [], "other") == one


@pytest.mark.parametrize("found, wins", [({"gas_leak", "electric_shock"}, "gas_leak"), ({"drowning", "seizure"}, "drowning")])
def test_a_warning_about_the_place_wins(found, wins):
    """Krishna decided: "do not touch any switch" and "do not go into the water" must be shown."""
    assert guide_rules.choose(found, [], "other") == wins
    for one in found:
        assert guide_rules.choose({one}, [], "other") == one


# --- know your rights


@pytest.mark.parametrize(
    "message, lines",
    [
        ("there was a car accident", ["good_samaritan", "hospital_payment"]),
        ("my husband beats me", ["dv_rights", "zero_fir"]),
        ("some men attacked me", ["zero_fir", "fir_refused"]),
        ("a man molested my 7 year old daughter", ["child_abuse"]),
        ("money was deducted from my account", ["fraud_now"]),
    ],
)
@pytest.mark.parametrize("language", LANGUAGES)
def test_rights_come_after_the_steps(message, lines, language):
    steps = texts(chat(message, language=language))
    expected = [RIGHTS_LABEL[language] + RIGHTS[line][language] for line in lines]
    assert steps[-len(lines) :] == expected
    assert not [step for step in steps[: -len(lines)] if step.startswith(RIGHTS_LABEL[language])]


def test_no_rights_in_medical_guides_and_for_an_injured_user():
    for message in ("my father has chest pain", "I had a bike accident and I am bleeding", "asdf"):
        assert RIGHTS_LABEL["english"] not in " ".join(texts(chat(message)))


@pytest.mark.parametrize(
    "today, message, is_shown",
    [
        (date(2026, 12, 31), "money was deducted from my account just now", False),
        (date(2027, 1, 1), "money was deducted from my account just now", True),
        (date(2027, 1, 1), "money was deducted from my account yesterday", False),
        (date(2027, 1, 2), "money was deducted from my account yesterday", True),
        (date(2027, 1, 5), "money was deducted from my account", False),  # nobody knows when
        (date(2027, 1, 10), "money was deducted from my account 2 weeks ago", False),
        (date(2027, 1, 10), "money was deducted from my account a few days ago", True),
        (date(2027, 1, 5), "money was deducted from my account a few days ago", False),
        (date(2027, 1, 10), "last month money was deducted from my account", False),
        (date(2027, 2, 20), "money was deducted from my account 3 days ago", True),
        (date(2027, 1, 1), "abhi mere account se paise kat gaye", True),
        (date(2027, 1, 1), "कल मेरे खाते से पैसे कट गए", False),
    ],
)
def test_the_new_fraud_rule_only_for_fraud_in_2027(monkeypatch, today, message, is_shown):
    monkeypatch.setattr(core, "_today", lambda: today)
    body = chat(message)
    line = RIGHTS["fraud_2027"][body["language"]]
    assert (line in " ".join(texts(body))) is is_shown


def test_no_promise_that_money_comes_back():
    for by_language in RIGHTS.values():
        assert not re.search(r"(?:get|come) .*back|refund|wapas|वापस", " ".join(by_language.values()))


# --- the rules behind it


def test_guide_rules_never_change_the_danger_signs():
    for messages in LOOK_ALIKES.values():
        for message in messages:
            before = rules.danger_signs(message)
            guide_rules.hints(message)
            assert rules.danger_signs(message) == before
            assert (chat(message)["urgency"] == "critical") is bool(before)
