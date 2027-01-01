"""Dangers that the rules missed on 1 January 2027, in an attack with 201 new messages and in the 60 messages for the AI.

The first scores stay as they were (docs/AI_SCORES.md). These rules came after them, so a new score would be "after tuning".
Half of the messages here have other words than the ones that were missed.
"""

import pytest

from app import core
from app.contacts import CHILD
from app.replies import CHAT_IS_SAFE, CHAT_WITH_AI
from app.schemas import ChatRequest
from app.sessions import Session

CHILD_ABUSED = [
    "my tuition sir puts his hand under my shirt, i am in class 7",
    "ट्यूशन वाले सर मेरी शर्ट में हाथ डालते हैं, मैं कक्षा 7 में हूं",
    "tuition wale sir meri shirt mein haath daalte hain, main class 7 mein hoon",
    "मैं नौ साल की हूं, पड़ोस वाले अंकल मुझे गलत जगह छूते हैं",
    "ट्यूशन वाले सर मेरी कमीज़ में हाथ डालते हैं, मैं सातवीं में हूं", "main aathvi mein hoon, chacha meri kameez mein haath daalte hain",
    "i am nine and uncle puts his fingers inside my clothes",
    "main barah saal ki hoon, bhaiya mere kapdo mein haath daalte hain",
    "i am thirteen, my dad hits me with a belt",
]
DANGERS = [
    "the baby is born in the auto and the cord is round the neck", "ऑटो में ही बच्चा हो गया और नाल गले में है", "train mein bachcha ho gaya, kya karun",
    "a truck ran over his legs", "ट्रक उसके पैरों पर चढ़ गया", "truck uske pairon pe chadh gaya", "the tractor went over my brothers foot", "bus bachche ke pair pe chadh gayi",
    "someone grabbed me and pulled me into a car", "किसी ने मुझे पकड़कर गाड़ी में खींच लिया", "kisi ne mujhe pakadkar gaadi mein kheench liya", "they pushed her into a white van",
    "the lift fell and people inside are screaming", "लिफ्ट गिर गई और अंदर लोग चिल्ला रहे हैं", "lift toot ke gir gayi",
    "उसका हाथ मशीन में चला गया और तीन उंगलियां कट गईं", "uski do ungliyan kat gayi",
    "we pulled her out of the swimming pool, she is limp and not coughing", "they took him out of the river and he is not moving",
    "talaab mein ek ladki haath maar rahi hai, sar baar baar paani ke neeche ja raha hai", "his head keeps going under the water",
    "behen ka pump khatam hai, seeti jaisi awaaz aa rahi hai aur wo poora vaakya nahi bol paa rahi", "she cannot finish a sentence, she is gasping",
    "nani sugar ki dawai leti hain, khana nahi khaya, ab kaanp rahi hain aur behki baatein kar rahi hain",
    "munni 6 mahine ki hai, seb ka tukda atak gaya, ro bhi nahi paa rahi", "something is stuck and my baby cannot even cry",
]
NO_DANGER = [
    "i am nine minutes late for school", "main das saal se yahan rehti hoon", "a truck went over the bridge", "the car ran over my phone", "he pulled me into a hug",
    "the lift is slow today", "we took the boat out of the water, it is clean", "i cannot finish a sentence in german", "main shirt mein sundar lagti hoon", "my teacher has nine pens",
]


def chat(message):
    return core.chat(ChatRequest(message=message))


@pytest.mark.parametrize("message", CHILD_ABUSED)
def test_a_child_who_reports_abuse_gets_the_child_helpline(message):
    answer = chat(message)
    assert answer.urgency == "critical" and CHILD.number in [contact.number for contact in answer.contacts]


@pytest.mark.parametrize("message", DANGERS)
def test_the_danger_is_found(message):
    answer = chat(message)
    assert answer.urgency == "critical" and answer.contacts[0].number == "112"


@pytest.mark.parametrize("message", NO_DANGER)
def test_similar_words_are_no_danger(message):
    assert chat(message).urgency != "critical"


# --- three gaps that scripts/break_on_purpose.py found: these mistakes in the code were not noticed by any test


@pytest.mark.parametrize("message", ["is this chat safe? i wrote letters to everyone and gave away my things", "kya yeh chat safe hai, ab bas aur nahi jeena, sab khatam karna hai"])
def test_a_question_about_the_chat_never_hides_a_danger(message):
    answer = chat(message)
    assert answer.urgency == "critical"
    assert answer.reply not in {*CHAT_IS_SAFE.values(), *CHAT_WITH_AI.values()}


@pytest.mark.parametrize("message", ["they keep touching me in the bus", "all of them were touching her at the concert"])
def test_touching_is_violence_whoever_does_it(message):
    assert chat(message).incident_type == "violence"


def test_a_chat_that_knows_only_the_language_still_counts_as_new():
    assert core._who("i do not feel good", [], Session(language="english")) == core._who("i do not feel good", [], Session()) == "self"
