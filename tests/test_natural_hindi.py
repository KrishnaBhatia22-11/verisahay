"""Messages the way people really write them in Hindi, found by reading as a Hindi speaker. All made up."""

import pytest

from app import core, rules
from app.schemas import ChatRequest


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("ससुराल वाले मुझे जलाने की कोशिश कर रहे हैं", "violence now"),
        ("sasural wale mujhe jalane ki koshish kar rahe hain", "violence now"),
        ("मैं घर में बंद हूँ और बाहर ताला है", "violence now"),
        ("main ghar mein band hu aur bahar se taala laga hai", "violence now"),
        ("एक आदमी मुझे घूर रहा है और पीछे आ रहा है", "being followed"),
        ("ek aadmi mere peeche aa raha hai", "being followed"),
        ("दादी साँस लेते समय घरघरा रही हैं", "not breathing"),
        ("ट्रेन से कोई कट गया", "serious injury"),
        ("train se ek aadmi kat gaya", "serious injury"),
        ("बच्चा पैदा होने वाला है", "childbirth"),
        ("bachcha paida hone wala hai", "childbirth"),
        ("मेरे टीचर ने मुझे गलत तरीके से छुआ, मैं दसवीं में हूँ", "child abuse"),
        ("mere teacher ne mujhe galat tarike se chhua main 8th class mein hu", "child abuse"),
        ("my teacher touched me, I am in class 9", "child abuse"),
    ],
)
def test_natural_hindi_shows_the_danger(message, sign):
    assert sign in rules.danger_signs(message)
    answer = core.chat(ChatRequest(message=message))
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"


@pytest.mark.parametrize(
    ("message", "incident"),
    [
        ("आँख में चूना चला गया", "medical_emergency"),
        ("aankh mein chuna chala gaya", "medical_emergency"),
        ("नकली पुलिस वाला पैसे माँग रहा है", "cyber_fraud"),
        ("nakli police wala paise maang raha hai", "cyber_fraud"),
        ("मेरे टीचर ने मुझे गलत तरीके से छुआ", "violence"),
    ],
)
def test_natural_hindi_gets_the_right_kind_of_help(message, incident):
    assert rules.detect_incident(message) == incident


@pytest.mark.parametrize(
    "message",
    [
        "दुकान बंद है और बाहर ताला है",
        "मैं घर में हूँ और टीवी बंद है",
        "मेरा दोस्त मेरे पीछे बैठता है",
        "दीया जलाने की कोशिश कर रहा हूँ",
        "ट्रेन से सफर कट गया",
        "मैं दसवीं में हूँ और पढ़ाई करता हूँ",
        "टीचर ने मुझे किताब दी",
    ],
)
def test_calm_hindi_shows_no_danger(message):
    assert not rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("nadi mein beh gaya", "drowning"),
        ("ladka nadi mein behh gaya", "drowning"),
        ("नदी में बह गया", "drowning"),
        ("padosi apne bachche ko rassi se baandh ke rakhta hai", "child abuse"),
        ("पड़ोसी बच्चे को रस्सी से बाँधकर रखता है", "child abuse"),
    ],
)
def test_more_natural_hinglish_dangers(message, sign):
    assert sign in rules.danger_signs(message)


@pytest.mark.parametrize(
    ("message", "incident"),
    [
        ("ladke mujhe chhed rahe hain", "violence"),
        ("लड़के मुझे छेड़ रहे हैं", "violence"),
        ("sasur galat nazar rakhta hai", "domestic_violence"),
        ("whatsapp hack ho gaya", "cyber_fraud"),
        ("job ke naam pe paise le liye", "cyber_fraud"),
        ("नौकरी के नाम पर पैसे ले लिए", "cyber_fraud"),
        ("dil ki dhadkan bahut tez hai", "medical_emergency"),
        ("my heart is racing", "medical_emergency"),
    ],
)
def test_more_natural_hinglish_help(message, incident):
    assert rules.detect_incident(message) == incident


@pytest.mark.parametrize(
    "message", ["seene pe pathar jaisa bhaari", "bachche pe chai gir", "zubaan ladkhada", "didi ghar pe akeli", "saans phool"]
)
def test_short_hinglish_is_answered_in_hinglish(message):
    assert rules.detect_language(message) == "hinglish"


@pytest.mark.parametrize("message", ["chest pain", "my son fell", "help me please", "he is on the roof", "gas smell in kitchen", "I am alone"])
def test_english_stays_english(message):
    assert rules.detect_language(message) == "english"
