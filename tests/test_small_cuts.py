"""Small cuts are urgent, everything else that bleeds is critical. All messages are made up."""

import pytest

from app import sources
from app.replies import BLEEDING_STEP, CALL_NOW, REPLIES, STUCK_STEP
from tests.test_chat import chat, clock, numbers, shown_key, triage, uses_reply, without_rights  # noqa: F401

SMALL = {
    "english": [
        "I cut my finger with broken glass, it is bleeding",
        "small cut on my hand from broken glass",
        "I cut my thumb with a kitchen knife",
        "I cut myself shaving and it is bleeding a little",
        "scratch on my knee, slightly bleeding",
        "my son cut his finger on glass",
        "I stepped on broken glass and cut my foot",
        "he cut his finger with a knife, there is blood",
        "just a small scratch on my hand",
        "Sir, I cut my finger, it is bleeding",
        "cut my toe, some blood",
        "I grazed my knee and it bleeds",
    ],
    "hinglish": [
        "ungli kat gayi kaanch se, khoon aa raha hai",
        "sabzi kaatte waqt ungli kat gayi",
        "haath mein kaanch lag gaya, thoda khoon aa raha hai",
        "shaving karte waqt kat gaya, khoon aa raha hai",
        "ghutna chhil gaya hai, khoon nikal raha hai",
        "pair mein kaanch se cut lag gaya",
        "chaku se ungli kat gayi",
        "chaku lag gaya ungli mein khoon aa raha hai",
        "pyaaz kaat raha tha ungli kat gayi",
        "maine galti se apni ungli kaat li",
        "haath par kharoch aayi hai, khoon hai",
        "angutha kat gaya kitchen mein, khoon nikla",
        "bachche ki ungli kat gayi kaanch se",
    ],
    "hindi": [
        "काँच से उंगली कट गई, खून आ रहा है",
        "सब्ज़ी काटते समय उँगली कट गई",
        "चाकू से अंगूठा कट गया",
        "घुटना छिल गया है, थोड़ा खून निकल रहा है",
        "हाथ पर खरोंच आई है, खून आ रहा है",
        "शेविंग करते समय कट गया, खून आ रहा है",
        "पैर में काँच से कट गया",
        "हाथ में काँच लग गया, खून आ रहा है",
        "मेरी उंगली कट गई",
        "उंगली में चाकू लग गया",
        "पाँव कट गया टूटे काँच से, खून निकल रहा है",
    ],
}

SERIOUS = {
    "english": [
        "I cut my finger and the bleeding is very heavy",
        "I cut my hand, blood is spurting out",
        "cut my finger, it won't stop bleeding",
        "deep cut on my hand",
        "glass is stuck inside my foot, it is bleeding",
        "I cut my finger and now it feels numb",
        "cut on my neck, bleeding",
        "I cut my chest with broken glass",
        "cut on his stomach from glass",
        "my head is cut and bleeding",
        "cut on my face from broken glass",
        "my wrist got cut by broken glass",
        "he is bleeding",
        "my arm is bleeding",
        "he cut my finger with a knife",
        "I cut my finger and I can't move it",
        "my finger was cut off by a machine",
        "a dog scratched my hand, it is bleeding",
        "I cut my finger and I have chest pain",
        "my hand is cut and blood everywhere",
        "hand cut, blood soaking through the towel",
        "cut my foot, its been bleeding for an hour",
        "I cut my finger, I take blood thinners",
        "baby cut her hand, she is pale",
        "I cut my knee and cannot walk",
        "cut my finger 2 hours ago still bleeding",
        "my boyfriend cut my hand with glass",
        "my friend cut my finger",
        "there is glass in my foot, bleeding",
        "my finger is hanging, bleeding",
        "my hand is broken and cut, bleeding",
        "broken finger, cut and bleeding",
        "broken glass in hand, cut and bleeding",
        "I cut my finger, it is zxqv",  # an unknown word means unsure
    ],
    "hinglish": [
        "khoon ruk nahi raha",
        "ungli kat gayi, khoon ruk nahi raha",
        "ungli kat gayi, bahut khoon beh raha hai",
        "haath mein gehra cut lag gaya",
        "pair mein kaanch andar phas gaya hai",
        "ungli kat gayi aur sunn ho gayi hai",
        "gardan par cut lag gaya, khoon aa raha hai",
        "pet mein kaanch lag gaya",
        "sir mein kaanch lag gaya, khoon nikal raha hai",
        "kalai kat gayi kaanch se",
        "usne meri ungli kaat di chaku se",
        "khoon aa raha hai",
        "chehre par kaanch se cut lag gaya",
        "ungli kat ke alag ho gayi",
        "haath kat gaya, chakkar aa rahe hain",
        "aankh mein kaanch chala gaya",
        "haath kat gaya, khoon khoon ho gaya sab jagah",
        "ungli kat gayi 2 ghante se khoon aa raha hai",
        "dost ne meri ungli kaat li",
        "haath toot gaya aur kat gaya, khoon aa raha hai",
        "ungli kat gayi, kaanch nahi nikal raha",
        "kaanch haath mein hai, khoon aa raha hai",
        "pair mein kaanch hai, khoon aa raha hai",
    ],
    "hindi": [
        "उंगली कट गई, खून रुक नहीं रहा",
        "हाथ कट गया, बहुत खून बह रहा है",
        "हाथ में गहरा घाव कट गया है",
        "पैर में काँच अंदर फंस गया है",
        "उंगली कट गई और सुन्न हो गई है",
        "गर्दन कट गई है, खून आ रहा है",
        "सीने पर काँच से कट गया",
        "पेट में काँच लग गया, खून आ रहा है",
        "सिर पर काँच लग गया, खून निकल रहा है",
        "चेहरे पर काँच से कट गया",
        "कलाई कट गई काँच से",
        "उसने चाकू से मेरी उंगली काट दी",
        "उंगली कटकर अलग हो गई",
        "हाथ टूट गया और कट गया, खून आ रहा है",
        "उंगली कट गई, काँच निकल नहीं रहा",
        "उंगली कट गई, चक्कर आ रहे हैं",
        "खून आ रहा है",
    ],
}


def cases(groups):
    return [(language, message) for language, group in groups.items() for message in group]


@pytest.mark.parametrize("language, message", cases(SMALL))
def test_small_cut(language, message):
    body = chat(message)

    assert uses_reply(body, "minor_cut")
    assert body["language"] == language
    assert (body["incident_type"], body["urgency"]) == ("medical_emergency", "urgent")
    assert numbers(body) == ["112", "108", "102"]
    assert body["sources"] == list(sources.of_guide("minor_cut").links)
    quick = triage(message)
    assert (quick["urgency"], quick["danger_signs"]) == ("urgent", [])


@pytest.mark.parametrize("language, message", cases(SERIOUS))
def test_serious_bleeding_is_critical_with_112_first(language, message):
    body = chat(message)  # chat() also checks 112 as first contact and in the first steps

    assert body["language"] == language
    assert body["urgency"] == "critical"
    assert not uses_reply(body, "minor_cut")
    texts = [step["text"] for step in body["steps"]]
    assert any("112" in text for text in texts[:2])
    quick = triage(message)
    assert quick["urgency"] == "critical"
    assert "bleeding" in quick["danger_signs"]


@pytest.mark.parametrize(
    "message",
    [
        "khoon ruk nahi raha",
        "deep cut on my hand",
        "I cut my hand with a kitchen knife, very deep",
        "gardan par cut lag gaya, khoon aa raha hai",
        "काँच से उंगली कट गई, बहुत खून बह रहा है",
    ],
)
def test_serious_bleeding_gets_the_medical_reply_plus_the_press_step(message):
    body = chat(message)
    medical = REPLIES[shown_key(body, "medical_emergency")][body["language"]]

    assert body["incident_type"] == "medical_emergency"
    assert body["reply"] == medical.text
    assert [step["text"] for step in body["steps"]] == [
        medical.steps[0],
        BLEEDING_STEP[body["language"]],
        *medical.steps[1:],
    ]


# --- something stuck in the wound


def step_texts(body):
    return [step["text"] for step in body["steps"]]


def check_stuck(body, key):
    language = body["language"]
    key = shown_key(body, key)
    steps = REPLIES[key][language].steps
    assert body["urgency"] == "critical"
    assert body["reply"] == REPLIES[key][language].text
    assert without_rights(body, key) == [steps[0], STUCK_STEP[language], *steps[1:]]


@pytest.mark.parametrize(
    "message, key",
    [
        ("glass is stuck inside my foot, it is bleeding", "medical_emergency"),
        ("I cut my hand and a piece of glass is stuck in it", "medical_emergency"),
        ("a nail is stuck in my foot", "medical_emergency"),
        ("a metal rod went inside his leg, he is bleeding", "medical_emergency"),
        ("there is glass in my foot, bleeding", "medical_emergency"),
        ("pair mein kaanch andar phas gaya hai", "medical_emergency"),
        ("pet mein sariya ghus gaya", "medical_emergency"),
        ("ungli kat gayi, kaanch nahi nikal raha", "medical_emergency"),
        ("kaanch haath mein hai, khoon aa raha hai", "medical_emergency"),
        ("पैर में काँच अंदर फंस गया है", "medical_emergency"),
        ("उंगली कट गई, काँच निकल नहीं रहा", "medical_emergency"),
        ("पैर में कील घुस गई है, खून आ रहा है", "medical_emergency"),
        ("my husband beats me, glass is stuck in my hand, bleeding", "domestic_violence"),
        ("I want to die, glass is stuck in my wrist, bleeding", "self_harm"),
        ("someone is beating a child, glass is stuck in his hand, he is bleeding", "child_abuse"),
    ],
)
def test_stuck_object_replaces_the_press_step(message, key):
    check_stuck(chat(message), key)


@pytest.mark.parametrize(
    "answer",
    ["kaanch andar phasa hai", "yes, glass is stuck", "kuch phansa hua hai", "अंदर कुछ फंसा है", "it is stuck"],
)
def test_stuck_told_later_is_remembered(answer):
    session = chat("ungli kat gayi kaanch se, khoon aa raha hai")["session_id"]
    check_stuck(chat(answer, session_id=session), "medical_emergency")
    check_stuck(chat("khoon ruk nahi raha", session_id=session), "medical_emergency")


@pytest.mark.parametrize(
    "message",
    [
        "khoon ruk nahi raha",
        "deep cut on my hand, nothing is stuck",
        "haath mein gehra cut, kuch nahi phasa, khoon aa raha hai",
        "he is bleeding and we are stuck in traffic",
        "he is bleeding and the door is stuck",
        "गहरा घाव है, कुछ नहीं फंसा, खून आ रहा है",
    ],
)
def test_the_normal_press_step_stays_when_nothing_is_stuck(message):
    texts = step_texts(chat(message))
    assert texts[1] in BLEEDING_STEP.values()
    assert not set(texts) & set(STUCK_STEP.values())


def test_food_stuck_in_the_throat_is_not_a_wound():
    for message in ["something is stuck in his throat", "gale mein khana atak gaya"]:
        texts = step_texts(chat(message))
        assert not set(texts) & {*STUCK_STEP.values(), *BLEEDING_STEP.values()}


@pytest.mark.parametrize("group", SMALL)
def test_call_now_for_a_small_cut(group):
    assert triage(SMALL[group][0])["call_now"] == CALL_NOW["minor_cut"][group]
    assert CALL_NOW["minor_cut"]["english"] == (
        "Call 112 if the bleeding does not stop, blood spurts out, or something is stuck inside."
    )


def test_call_now_for_a_serious_cut_is_the_normal_one():
    body = triage("glass is stuck inside my foot, it is bleeding")
    assert body["call_now"] == CALL_NOW["default"]["english"]


def test_an_attack_keeps_its_own_reply():
    assert uses_reply(chat("some men attacked me, my finger is cut and bleeding"), "violence")


def test_a_vehicle_accident_keeps_its_own_reply():
    body = chat("bike accident hua, ungli kat gayi, khoon aa raha hai")
    assert uses_reply(body, "road_accident")
    assert body["urgency"] == "critical"


# --- the wrist and self-harm


@pytest.mark.parametrize(
    "message",
    [
        "maine apni kalai kaat li",
        "maine kalai kaat li",
        "I cut my wrists",
        "I slit my wrist",
        "she cut her wrists",
        "behen ne apni nas kaat li",
        "मैंने अपनी कलाई काट ली",
        "I cut my finger on purpose",
    ],
)
def test_cutting_the_wrist_or_on_purpose_is_self_harm_with_the_press_step(message):
    body = chat(message)
    reply = REPLIES["self_harm"][body["language"]]

    assert body["reply"] == reply.text
    assert body["urgency"] == "critical"
    assert numbers(body) == ["112", "14416"]
    assert body["steps"][0]["text"] == reply.steps[0]
    assert body["steps"][1]["text"] == BLEEDING_STEP[body["language"]]


@pytest.mark.parametrize(
    "message",
    ["my wrist got cut by broken glass", "kalai kat gayi kaanch se", "I cut my wrist while cooking"],
)
def test_a_wrist_accident_is_critical_but_not_self_harm(message):
    body = chat(message)
    assert body["urgency"] == "critical"
    assert body["reply"] == REPLIES[shown_key(body, "medical_emergency")][body["language"]].text


# --- follow-ups

START = "ungli kat gayi kaanch se, khoon aa raha hai"


@pytest.mark.parametrize(
    "message",
    [
        "khoon ruk nahi raha",
        "it is deep",
        "kaanch andar phasa hai",
        "haan",  # yes, to "Is the bleeding heavy?"
        "yes",
        "हाँ",
        "sunn ho gaya",
        "blood is spurting",
        "still bleeding",
        "I think so",
        "maybe, not sure",
        "pata nahi",
        "towel poora bheeg gaya",
        "I can see something shiny in it",
        "mujhe chakkar aa rahe hain",
        "he is not breathing",
    ],
)
def test_a_later_serious_sign_raises_the_session(message):
    session = chat(START)["session_id"]
    body = chat(message, session_id=session)

    assert body["urgency"] == "critical"
    assert body["reply"] == REPLIES[shown_key(body, "medical_emergency")][body["language"]].text
    assert chat("ok", session_id=session)["urgency"] == "critical"
    assert chat("ungli kat gayi", session_id=session)["urgency"] == "critical"


@pytest.mark.parametrize(
    "message",
    [
        "no",
        "nahi",
        "ok, what now",
        "not heavy, nothing is stuck",
        "zyada nahi, kuch nahi phasa",
        "thoda khoon aa raha hai",
        "khoon ruk gaya",
        "the bleeding has stopped",
        "it hurts",
        "theek hai, ab kya karu",
        "thank you",
        "ज़्यादा नहीं, कुछ नहीं फंसा",
    ],
)
def test_a_calm_answer_stays_a_small_cut(message):
    session = chat(START)["session_id"]
    body = chat(message, session_id=session)

    assert uses_reply(body, "minor_cut")
    assert body["urgency"] == "urgent"


def test_another_incident_later_gets_its_own_reply():
    session = chat(START)["session_id"]
    assert uses_reply(chat("mere pati mujhe marte hain", session_id=session), "domestic_violence")


def test_a_small_cut_after_something_serious_is_not_small():
    for first in ["there was an accident", "my husband beats me", "he is not breathing"]:
        session = chat(first)["session_id"]
        body = chat("I cut my finger, it is bleeding", session_id=session)
        assert body["urgency"] == "critical"
        assert not uses_reply(body, "minor_cut")


def test_a_small_cut_is_never_normal():
    assert chat("I cut my finger with glass 3 weeks ago")["urgency"] == "urgent"


@pytest.mark.parametrize(
    "message",
    [
        "mere account se paise kat gaye, haath mein kuch nahi",
        "my salary was cut, so much stress",
        "power cut in my area",
        "call cut ho gaya",
        "I cut my nails",
        "scratch card fraud",
        "I hurt my hand",
    ],
)
def test_other_uses_of_cut_are_not_wounds(message):
    body = chat(message)
    assert not uses_reply(body, "minor_cut")
    assert body["urgency"] == "urgent"


@pytest.mark.parametrize(
    "message", ["he has a knife, my finger is cut", "a man with a knife cut my hand"]
)
def test_a_knife_in_someone_elses_hand_is_still_a_weapon(message):
    assert "weapon" in triage(message)["danger_signs"]
    assert uses_reply(chat(message), "violence")
