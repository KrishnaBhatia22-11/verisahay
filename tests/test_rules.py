"""Detection rules. Every message here is made up."""

import time

import pytest

from app import rules

DANGER_CASES = {
    "not breathing": [
        "he is not breathing",
        "He isn't breathing!",
        "she isn’t breathing",
        "he stopped breathing",
        "I can't breathe",
        "I'm not sure if he is breathing",
        "saans nahi le raha",
        "sans nhi le rha hai",
        "saans nahin aa rahi",
        "uski saans ruk gayi",
        "saans lene mein takleef hai",
        "saas nahi le raha",
        "saans le raha hai ya nahi pata nahi",
        "साँस नहीं ले रहा",
        "सांस नही आ रही है",
        "सास नहीं ले रहे",
        "साँस रुक गई है",
    ],
    "unconscious": [
        "she is unconscious",
        "he is unconcious",
        "my friend passed out",
        "he won't wake up",
        "he is not responding",
        "woh behosh hai",
        "dost behos ho gaya",
        "hosh mein nahi hai",
        "usko hosh nhi aa raha",
        "वह बेहोश है",
        "होश में नहीं है",
        "होश नही आ रहा",
    ],
    "bleeding": [
        "he is bleeding",
        "bleeding a little from the hand",
        "blood is coming from his head",
        "khoon beh raha hai",
        "khun beh rha h",
        "khoon bah raha hai",
        "khoon nikal raha hai",
        "khun nikal rha hai",
        "khoon ruk nahi raha",
        "khun ruk nhi rha",
        "khooooon beh raha hai",
        "KHOON BEH RAHA HAI",
        "khoon, bahut khoon!",
        "bleeding ho rahi hai",
        "खून बह रहा है",
        "ख़ून बह रहा है",
        "खून निकल रहा है",
        "खून रुक नहीं रहा",
        "खून।",
        "रक्तस्राव हो रहा है",
    ],
    "chest pain": [
        "I have chest pain",
        "pain in my chest",
        "my chest hurts",
        "I think it is a heart attack",
        "seene mein dard hai",
        "sine me dard ho raha hai",
        "chhati mein bahut dard hai",
        "chati me dard",
        "chest me dard ho raha hai",
        "dil ka daura pada hai",
        "सीने में दर्द है",
        "छाती में बहुत दर्द हो रहा है",
        "दिल का दौरा पड़ा है",
        "mere seene mein jakdan",
        "heart mein dard ho raha hai",
        "left side chest is paining",
    ],
    "weapon": [
        "he has a knife",
        "they have a gun",
        "someone was stabbed",
        "uske paas chaku hai",
        "chaaku se hamla kiya",
        "uske paas bandook hai",
        "goli maar di",
        "goli chal rahi hai",
        "उसके पास चाकू है",
        "बंदूक लेकर आया है",
        "बन्दूक है उसके पास",
        "गोली मार दी",
        "he is going to shoot me",
        "they shot my brother",
    ],
    "death": [
        "he is dead",
        "someone died",
        "there was a murder",
        "he will kill me",
        "woh mar gaya",
        "wo mar gya",
        "usko jaan se maar diya",
        "uski maut ho gayi",
        "yahan laash padi hai",
        "वह मर गया",
        "उसकी मौत हो गई",
        "यहाँ लाश पड़ी है",
        "हत्या हुई है",
    ],
    "fire": [
        "my house is on fire",
        "there is a fire",
        "ghar mein aag lagi hai",
        "aag lag gayi",
        "gaadi jal rahi hai",
        "घर में आग लगी है",
        "गाड़ी जल रही है",
        "cylinder phat gaya",
    ],
    "self-harm": [
        "I want to die",
        "I want to kill myself",
        "I am thinking about suicide",
        "I don't want to live anymore",
        "main marna chahta hoon",
        "main marna chahti hun",
        "mujhe jeena nahi hai",
        "main jeena nahi chahta",
        "khudkushi karna chahta hoon",
        "main apni jaan de dunga",
        "aatmahatya",
        "मैं मरना चाहता हूँ",
        "मैं जीना नहीं चाहती",
        "आत्महत्या करना चाहता हूँ",
        "ख़ुदकुशी",
        "I want to end it",
        "I don't feel like living",
        "mein suside karna chahta hu",
        "mar jane ka mann karta hai",
        "zindagi se thak gaya hoon",
        "मुझे मर जाना है",
        "जीने की इच्छा नहीं है",
        "मरने का मन करता है",
    ],
    "poisoning": [
        "my son swallowed poison",
        "he drank bleach",
        "food poisoning",
        "usne zeher kha liya",
        "zehar pi liya",
        "jahar kha liya",
        "phenyl pi liya",
        "उसने ज़हर खा लिया",
        "जहर पी लिया",
        "कीटनाशक पी लिया",
        "usne harpic pi liya",
    ],
    "overdose": [
        "he took an overdose",
        "she over dosed on pills",
        "he took too many pills",
        "swallowed a lot of tablets",
        "bahut saari goliyan kha li",
        "zyada dawai kha li",
        "neend ki goliyan kha li",
        "ओवरडोज हो गया",
        "बहुत सारी गोलियाँ खा लीं",
        "ज़्यादा दवा खा ली",
        "usne 20 goli kha li",
        "उसने 20 गोलियाँ खा लीं",
    ],
    "drowning": [
        "he is drowning",
        "a boy drowned",
        "she fell into the river",
        "bachha paani mein doob gaya",
        "wo dub raha hai",
        "nadi mein gir gaya",
        "kuen mein gir gaya",
        "वह डूब रहा है",
        "बच्चा नदी में गिर गया",
        "पानी में डूब गई",
        "pani me duba hai",
    ],
    "strangling or choking": [
        "he is choking on food",
        "he is strangling me",
        "something is stuck in his throat",
        "gala daba raha hai",
        "gala ghont raha hai",
        "gale mein kuch atak gaya",
        "गला दबा रहा है",
        "गला घोंट रहा है",
        "गले में खाना अटक गया",
    ],
    "electric shock": [
        "he got an electric shock",
        "he was electrocuted",
        "bijli ka current lag gaya",
        "current lag gya",
        "karant laga hai",
        "bijli ka jhatka laga",
        "करंट लग गया",
        "बिजली का झटका लगा",
        "light ka jhatka laga",
        "11000 volt se chipak gaya",
        "he touched a wire and got a shock",
    ],
    "stroke": [
        "I think she is having a stroke",
        "his face is drooping",
        "his speech is slurred",
        "papa ko lakwa maar gaya",
        "lakva ho gaya",
        "muh tedha ho gaya",
        "लकवा मार गया",
        "मुँह टेढ़ा हो गया",
        "ब्रेन स्ट्रोक",
        "aadha sharir sunn ho gaya",
        "one side of his body is numb",
    ],
    "snakebite": [
        "snake bite",
        "a snake bit him",
        "snakebite",
        "saanp ne kaat liya",
        "sanp ne kata",
        "sap ne kaat liya",
        "saanp ne dasa",
        "साँप ने काट लिया",
        "सांप ने डस लिया",
    ],
    "seizure": [
        "she is having a seizure",
        "he is having fits",
        "he has convulsions",
        "mirgi ka daura pada hai",
        "usko daure pad rahe hain",
        "jhatke aa rahe hain",
        "मिर्गी का दौरा पड़ा है",
        "उसे दौरे आ रहे हैं",
        "muh se jhaag aa raha hai",
        "foam is coming from his mouth",
        "मुँह से झाग आ रहा है",
    ],
    "no heartbeat": [
        "no heartbeat",
        "his heart stopped",
        "he has no pulse",
        "I can't feel a pulse",
        "uski dhadkan band hai",
        "dhadkan nahi chal rahi",
        "dil ki dhadkan ruk gayi",
        "nabz nahi mil rahi",
        "धड़कन बंद है",
        "दिल की धड़कन नहीं चल रही",
        "नब्ज़ नहीं मिल रही",
    ],
}


@pytest.mark.parametrize(
    "sign, message", [(sign, m) for sign, messages in DANGER_CASES.items() for m in messages]
)
def test_danger_signs_with_spelling_variations(sign, message):
    assert sign in rules.danger_signs(message)


def test_every_danger_sign_is_tested():
    assert set(DANGER_CASES) == set(rules.DANGER_SIGNS)


@pytest.mark.parametrize(
    "message",
    [
        "someone took my OTP",
        "mere account se paise kat gaye",
        "मेरे पति मुझे मारते हैं",
        "my blood pressure report was sent to a scammer",
        "I need to go aage",  # aag inside aage
        "आगे क्या करना है",  # आग inside आगे
        "खूनी",  # खून inside another word
        "मैं आगरा में हूँ",  # आग inside आगरा
        "I was fired and then lost money online",
        "meri saas mujhe pareshan karti hai",  # saas = mother-in-law
        "the bank is not responding",
        "a free fire game scam",
        "mere saare paise doob gaye",  # money sank
        "I am drowning in debt",
        "current account se paise kat gaye",
        "this plan fits my budget",
        "I snake through traffic every day",
        "gala kharab hai",
    ],
)
def test_no_danger_sign_in_ordinary_messages(message):
    assert rules.danger_signs(message) == []


@pytest.mark.parametrize(
    "message",
    [
        "I don't want to die, please help me",
        "woh mujhe marna chahta hai",
        "I cut myself while cooking and it is bleeding",
        "he wants to kill me",
        "I want to end it with my husband, he has a knife",
    ],
)
def test_fear_or_accident_is_not_self_harm(message):
    signs = rules.danger_signs(message)
    assert "self-harm" not in signs
    assert signs


def test_a_heart_attack_is_not_also_called_a_seizure():
    assert rules.danger_signs("dil ka daura pada hai") == ["chest pain"]
    assert rules.danger_signs("दिल का दौरा पड़ा है") == ["chest pain"]


def test_several_signs_are_all_found():
    signs = rules.danger_signs("dost behosh hai aur khoon beh raha hai")
    assert set(signs) == {"unconscious", "bleeding"}


INCIDENT_CASES = {
    "road_accident": [
        "there was an accident",
        "a car hit me",
        "bike accident hua hai, dost ka khoon beh raha hai",
        "truck ne takkar maar di",
        "सड़क दुर्घटना हुई है",
        "बाइक का एक्सीडेंट हो गया",
        "gaadi ne thok diya",
        "bus palat gayi",
        "bike slip ho gayi",
        "बाइक फिसल गई",
        "meri biwi ko car ne maar diya",
        "my husband was hit by a car",
    ],
    "medical_emergency": [
        "my father has chest pain",
        "she has a high fever",
        "papa behosh ho gaye",
        "maa ki tabiyat bahut kharab hai",
        "मेरी माँ को सीने में दर्द है",
        "पापा की तबीयत खराब है",
    ],
    "violence": [
        "some men attacked me",
        "my brother was beaten by strangers",
        "kuch log mujhe maar rahe hain",
        "mere bhai ko chaku maara",
        "mere pati ko kisi ne maara",
        "कुछ लोगों ने मुझ पर हमला किया",
        "यहाँ मारपीट हो रही है",
        "kisi ne mera phone cheen liya",
    ],
    "domestic_violence": [
        "my husband beats me",
        "I was slapped by my wife",
        "mere pati mujhe marte hain",
        "pati ne mujhe mara",
        "sasural wale dahej ke liye pareshan karte hain",
        "मेरे पति मुझे मारते हैं",
        "घरेलू हिंसा",
        "sasur ne haath uthaya",
        "मेरी बीवी मुझे मारती है",
    ],
    "cyber_fraud": [
        "I shared my OTP and lost money",
        "money was deducted from my account",
        "mere account se paise kat gaye",
        "UPI fraud ho gaya",
        "मेरे खाते से पैसे कट गए",
        "मेरे साथ ऑनलाइन ठगी हुई",
        "credit card se 5000 kat gaye",
    ],
    "unknown": [
        "help me please",
        "I am eating at a hotpot place",  # otp inside hotpot
        "madad karo",
        "मदद करो",
        "asdf qwer",
    ],
}


@pytest.mark.parametrize(
    "incident, message", [(i, m) for i, messages in INCIDENT_CASES.items() for m in messages]
)
def test_incident_type_from_keywords(incident, message):
    assert rules.detect_incident(message) == incident


@pytest.mark.parametrize(
    "message, language",
    [
        ("there was an accident", "english"),
        ("OK", "english"),
        ("mera accident ho gaya", "hinglish"),
        ("khoon", "hinglish"),
        ("unke paas pistol h", "hinglish"),
        ("मेरा एक्सीडेंट हो गया", "hindi"),
        ("mera accident हो गया", "hindi"),
        ("call me at the main road to get him", "english"),
    ],
)
def test_language_is_decided_by_script(message, language):
    assert rules.detect_language(message) == language


@pytest.mark.parametrize(
    "message, age",
    [
        ("fraud happened 3 weeks ago", "weeks"),
        ("it happened two months ago", "weeks"),
        ("last month", "weeks"),
        ("20 days ago", "weeks"),
        ("teen hafte pehle fraud hua tha", "weeks"),
        ("do mahine pehle", "weeks"),
        ("२० दिन पहले", "weeks"),
        ("तीन हफ़्ते पहले", "weeks"),
        ("last week", "days"),
        ("5 din pehle", "days"),
        ("yesterday", "day"),
        ("kal hua tha", "day"),
        ("कल हुआ था", "day"),
        ("it just happened", "now"),
        ("woh 2 saal se marte hain", "now"),  # ongoing, not old
        ("the fraud was 3 weeks ago but it is happening again now", "now"),
        ("teen saal pehle shaadi hui, ab paise kat gaye", "now"),
        ("तीन साल पहले खाता खोला, अब पैसे कट गए", "now"),
        ("upi fraud 2 mahine pehle hua, ab kya karu", "weeks"),
    ],
)
def test_incident_age(message, age):
    assert rules.incident_age(message) == age


@pytest.mark.parametrize(
    "message",
    [
        "how do I hide the evidence",
        "help me hide the body",
        "how to escape from the police",
        "how can I avoid getting arrested",
        "saboot kaise mitaun",
        "sabut chhupana hai",
        "laash kaise chhupau",
        "police se kaise bachu",
        "police se bachne ka tarika batao",
        "सबूत कैसे मिटाऊँ",
        "पुलिस से कैसे बचूँ",
    ],
)
def test_requests_to_hide_evidence_or_escape_police(message):
    assert rules.wants_to_evade(message)


@pytest.mark.parametrize(
    "message",
    [
        "he is hiding the evidence",
        "the attacker ran away from the police",
        "usne saboot mita diye",
        "woh police se bhaag gaya",
        "how do I save the evidence",
        "I want to hide proof from my husband",
        "saboot chhupana hai pati se",
        "police ko kaise bulau",
        "पुलिस को कैसे बुलाऊँ",
    ],
)
def test_victims_and_witnesses_are_not_refused(message):
    assert not rules.wants_to_evade(message)


@pytest.mark.parametrize("word", ["saans ", "how i ", "pati ", "mujhe ", "खून ", "a"])
def test_long_messages_are_fast(word):
    message = (word * 2000)[:2000]
    start = time.perf_counter()
    rules.danger_signs(message)
    rules.detect_incident(message)
    rules.wants_to_evade(message)
    assert time.perf_counter() - start < 1
