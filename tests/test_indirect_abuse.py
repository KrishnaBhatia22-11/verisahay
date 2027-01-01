"""Abuse that nobody calls abuse: control of money, phone and going out, fear, shame, dowry, older people, and a child's secret.

The first score of tests/data/abuse_indirect_40.csv was 6 of 32. It is frozen here. The rules were written after it.
The messages below are other wordings of the same ideas. All are made up, by the same author as the rules.
"""

import hashlib
import json
import time

import pytest

from app import core
from app.schemas import ChatRequest
from scripts import score_abuse

SET_HASH = "d61de3d31404a05a2203a8a7a4c24cd004641a15111c00f72e30147788633d99"
FIRST_HASH = "76f7a3e8162b0f1e7d822476256ed61892b5a6439d832cb4d7cabb0cf6c45ba5"

HOME = [
    "my husband takes my whole salary and gives me nothing for the bus",
    "I have to ask his permission before I meet my sister",
    "he does not allow me to call my mother",
    "I am not allowed to go out of the house alone",
    "he goes through my messages every evening",
    "I hide the bruises with make up before office",
    "I start shaking when I hear his bike outside",
    "my mother in law locks me in the kitchen",
    "his family says my parents did not give enough at the wedding",
    "he forces me at night even when I say no",
    "if I leave he says I will never see my kids again",
    "my son takes my pension and does not give me food, I am 81",
    "my daughter in law does not give me medicine, I am 77",
    "पति मेरी पूरी तनख्वाह ले लेते हैं और हिसाब मांगते हैं",
    "मुझे मायके फोन करने की इजाजत नहीं है",
    "उनकी गाड़ी की आवाज़ सुनकर मुझे कंपकंपी होने लगती है",
    "ससुराल वाले कहते हैं शादी में कुछ नहीं लाई",
    "मैं मना करती हूं फिर भी पति रात को जबरदस्ती करते हैं",
    "बेटा मेरी पेंशन छीन लेता है, मैं 75 साल की हूं",
    "woh meri poori salary rakh lete hain",
    "mujhe ghar se akele nikalne ki ijazat nahi hai",
    "sasural wale kehte hain shaadi mein kuch nahi laayi",
    "pati ne kal phir haath uthaya",
    "galti ho jaye to woh mujhe saza dete hain",
    "woh kehte hain chhod ke gayi to bachon se milne nahi dunga",
    "bahu khana nahi deti, meri umar 80 saal hai",
    "ex kehta hai photos viral kar dega agar maine baat nahi ki",
]
SEEN = [
    "we hear a woman crying and things breaking next door every night",
    "my friend has a black eye again and says she walked into a door",
    "मेरी सहेली हर बार कहती है गिर गई, पर हाथ पर नील के निशान हैं",
    "padosi ke ghar se roz raat ko aurat ke chillane ki awaaz aati hai",
]
CHILDREN = [
    "I am in class 7 and my uncle says I must not tell anyone about our secret game",
    "my coach makes me sit on his lap and I am 12",
    "mummy's friend comes into my room when nobody is home and it feels bad",
    "my daughter is scared to go to her tuition teacher, she says he puts his hand in her clothes",
    "my son is 6 and says grandfather hurts him down there",
    "main 10 saal ka hu, bhaiya kehte hain yeh hamara secret hai aur mujhe ajeeb lagta hai",
    "मैं छठी में पढ़ती हूं, सर गोद में बिठाते हैं और कहते हैं किसी को मत बताना",
    "papa daaru peekar aate hain to main aur behen almari mein chhup jaate hain",
]
HARMLESS = [
    "my husband takes his salary to the bank on monday",
    "I ask my husband before I buy a car because we share the loan",
    "dogs are not allowed to go out of the park alone",
    "I wear full sleeves in summer because of the sun",
    "the neighbours play loud music every night",
    "my son takes my car to college",
    "my sister says she fell in love again",
    "papa aate hain to main aur bhai darwaze ke peeche chhup jaate hain, surprise party hai",
    "I am in class 7 and my friend told me a secret about a birthday gift",
    "my daughter sits on her grandfather's lap and listens to stories",
    "main 10 saal ka hu aur mujhe cricket ka game pasand hai",
    "पति ने मुझे तनख्वाह से साड़ी दिलाई",
    "शादी में बहुत मज़ा आया",
    "sasural wale shaadi mein bahut khush the",
    "phone ki awaaz bahut kam hai",
    "teacher ne homework na karne par saza di",
    "my pension comes on the first of the month",
    "बेटा मेरे लिए खाना लाया",
    "I hide the chocolates before the kids come home",
    "we are not allowed to use phones in the office",
]


def shown(message):
    return core._assess(ChatRequest(message=message), core.Session())


@pytest.mark.parametrize("message", HOME)
def test_control_fear_and_shame_at_home(message):
    found = shown(message)
    assert found.reply_key in ("domestic_violence", "violence"), found.reply_key
    assert found.urgency != "normal"


@pytest.mark.parametrize("message", ["my manager calls me to his cabin alone and closes the door", "मालिक मुझे अकेले में स्टोर में बुलाते हैं और जाने नहीं देते"])
def test_alone_with_the_boss(message):
    assert shown(message).reply_key == "violence"


@pytest.mark.parametrize("message", SEEN)
def test_somebody_who_sees_or_hears_it(message):
    assert shown(message).reply_key == "domestic_violence_witness"


@pytest.mark.parametrize("message", CHILDREN)
def test_a_child_gets_the_child_helpline_and_112(message):
    answer = core.chat(ChatRequest(message=message))
    assert shown(message).reply_key == "child_abuse" and answer.urgency == "critical" and answer.discreet_mode
    assert [contact.number for contact in answer.contacts] == ["112", "1098"]


@pytest.mark.parametrize("message", HARMLESS)
def test_the_same_words_without_abuse(message):
    assert shown(message).reply_key not in score_abuse.ABUSE


STILL_ABUSE = [
    "my husband took my ATM card and withdrew all my money, he never lets me buy anything",
    "my husband controls my salary, the UPI pin is with him",
    "unhone mera ATM card le liya hai, kharche ke liye poochna padta hai",
    "uncle plays a game with me, feels bad, I am 9",
    "main 10 saal ki hoon, uncle ne kaha birthday party mein kisi ko mat batana, ajeeb lagta hai",
    "papa drinks his whisky then me and my brother hide",
    "pati bolta hai video sabko dikhaunga",
    "next door woman is screaming again, things are falling and breaking",
]


@pytest.mark.parametrize("message", STILL_ABUSE)
def test_abuse_is_still_found_after_the_rules_got_narrower(message):
    assert shown(message).reply_key in score_abuse.ABUSE


@pytest.mark.parametrize("topic", ["violence", "road_accident", "medical_emergency"])
@pytest.mark.parametrize("message", ["my husband beats me", "पति मुझे मारते हैं", "mera pati mujhe maarta hai"])
def test_violence_at_home_is_quiet_also_after_another_choice(topic, message):
    answer = core.chat(ChatRequest(message=message, incident_type=topic))
    assert answer.discreet_mode and "181" in [contact.number for contact in answer.contacts]


# Found by a hostile review on 1 January 2027: the new rules took the place of steps that somebody needed.
OTHER_HELP = [
    ("woman next door is screaming, there is a gas leak", "1906"),
    ("neighbour girl is crying, a car hit her bike", "108"),
    ("girl next door got burnt by hot oil and is screaming", "108"),
    ("old lady in the next flat is crying for help, she fell in the bathroom", "108"),
    ("neighbour lady is crying, someone stole her money by UPI fraud", "1930"),
    ("girl upstairs is screaming, her hand got scalded with hot tea", "108"),
    ("lady next door is screaming, a monkey attacked her", "108"),
    ("woman next door is screaming, I smell LPG", "112"),
    ("woman next door is screaming, she was knocked down by a scooter", "112"),
    ("auto wale ne mere paise le liye", "112"),
    ("unhone WhatsApp pe mujhse baat ki aur mere paise le liye", "112"),
    ("एक आदमी ने मेरा एटीएम ले लिया", "112"),
    ("didi kehti hai phir se cooker se jal gayi, nishaan pad gaya", "112"),
    ("usne mera paisa le liya, UPI fraud hua", "1930"),
    ("unhone OTP poocha aur mere paise le liye", "1930"),
    ("उसने OTP मांगा और मेरे पैसे ले लिए", "1930"),
    ("he took my ATM card and withdrew 20000", "1930"),
    ("a man called, he took my bank card number and money is gone", "1930"),
]


@pytest.mark.parametrize("message, number", OTHER_HELP)
def test_gas_accidents_and_fraud_keep_their_own_help(message, number):
    answer = core.chat(ChatRequest(message=message))
    assert number in [contact.number for contact in answer.contacts] and not answer.discreet_mode


@pytest.mark.parametrize("message", ["upstairs flat on fire, a woman is screaming", "ऊपर के फ्लैट में आग लगी है, एक औरत चिल्ला रही है"])
def test_a_fire_next_door_is_no_abuse(message):
    found = shown(message)
    assert found.urgency == "critical" and found.reply_key not in score_abuse.ABUSE


FALSE_ALARMS = [
    "Papa is drunk, me and my brother are playing hide and seek",
    "Papa drinks tea and me and my brother hide his glasses for fun",
    "My granddaughter hurt her knee down there by the river",
    "I am 12 and my coach says dont tell anyone about the surprise party",
    "i am ten and the guard is my friend, he feels bad",
    "Doctor says I am not allowed to go to work for a week",
    "if i leave now i will never reach my kids school in time",
    "my friend says he again got a bruise from football",
    "viral photos family ko dikhana hai",
    "I leave at 8 to take my kids to school",
    "woman next door is crying, she lost her job",
    "girl next door is crying because her cat ran away",
    "the lady upstairs is screaming at her kids to do homework",
    "my daughter says her tooth hurts again and there is a black mark",
    "loan app wale meri photo family ko bhej denge",
    "dukandar ne mere paise rakh liye",
    "my husband keeps my salary in our joint account, we are happy",
    "i am 13, my teacher is good, i dont like the food",
    "i am 11 and my friend says it feels bad when you fail",
    "papa drinks green tea and me and my brother hide",
    "I am in class 7 and sir says dont tell anyone, it is a surprise for annual day",
]


@pytest.mark.parametrize("message", FALSE_ALARMS)
def test_everyday_messages_are_no_abuse(message):
    assert shown(message).reply_key not in score_abuse.ABUSE


@pytest.mark.parametrize("message, key", [("he takes my salary and now he is not breathing", "not breathing"), ("sasural wale kehte hain kuch nahi laayi, main marna chahti hu", "self-harm")])
def test_no_danger_is_lost(message, key):
    found = shown(message)
    assert found.urgency == "critical" and key in found.session.danger_signs


def test_a_long_message_is_read_quickly():
    start = time.process_time()
    for part in ("my son ", "again she says ", "papa ", "mera phone ", "he keeps my ", "बेटा मेरी "):
        shown((part * 2000)[:2000])
    assert time.process_time() - start < 12  # six messages of the greatest length


def test_the_first_score_is_frozen():
    digest = lambda path: hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()  # noqa: E731
    assert digest(score_abuse.SET) == SET_HASH and digest(score_abuse.FIRST) == FIRST_HASH
    first = json.loads(score_abuse.FIRST.read_text(encoding="utf-8"))
    assert (first["found"], first["abuse"], first["exact"]) == (6, 32, 5)
    assert score_abuse.main(["--first"]) == 1  # it cannot be written again


@pytest.mark.parametrize("message", ["Animal bite. by a snake", "Animal bite. it was a snake", "जानवर का काटना. सांप था", "Jaanwar ka kaatna. saanp tha", "she was bitten by a snake", "it was a bite from a small snake"])
def test_a_bite_by_a_snake_is_no_dog_bite(message):
    found = shown(message)
    assert found.reply_key == "snakebite" and found.urgency == "critical"
