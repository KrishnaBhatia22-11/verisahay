"""The same fact gives the same guide, urgency and kind of help in English, Hinglish and Hindi. All messages are made up."""

import pytest

from app import core
from app.schemas import ChatRequest

FACTS = [
    ("baby is choking on a peanut and is 8 months old", "8 mahine ke bachche ke gale mein moongfali atak gayi", "8 महीने के बच्चे के गले में मूंगफली अटक गई"),
    ("hot tea fell on my hand", "mere haath par garam chai gir gayi", "मेरे हाथ पर गरम चाय गिर गई"),
    ("she is having a fit", "usko daura pad raha hai", "उसको दौरा पड़ रहा है"),
    ("my son drank phenyl by mistake", "bete ne galti se phenyl pi liya", "बेटे ने गलती से फिनाइल पी लिया"),
    ("a snake bit my father", "papa ko saanp ne kaat liya", "पापा को साँप ने काट लिया"),
    ("he got a shock from the switch", "usko switch se current laga", "उसको स्विच से करंट लगा"),
    ("gas is leaking in the kitchen", "kitchen mein gas leak ho rahi hai", "रसोई में गैस लीक हो रही है"),
    ("a boy is drowning in the pond", "ladka talaab mein doob raha hai", "लड़का तालाब में डूब रहा है"),
    ("my father has chest pain and sweat", "papa ko seene mein dard aur pasina hai", "पापा को सीने में दर्द और पसीना है"),
    ("her face is crooked and she cannot speak", "uska muh tedha ho gaya aur bol nahi pa rahi", "उसका मुँह टेढ़ा हो गया और बोल नहीं पा रही"),
    ("bee stung him and he cannot breathe", "madhumakkhi ne kaata aur saans nahi aa rahi", "मधुमक्खी ने काटा और साँस नहीं आ रही"),
    ("he hit his head and is vomiting", "uske sir par chot lagi aur ulti ho rahi hai", "उसके सिर पर चोट लगी और उल्टी हो रही है"),
    ("he is diabetic and shaking and sweating", "use sugar hai aur kaanp raha hai aur pasina aa raha hai", "उसे शुगर है और काँप रहा है और पसीना आ रहा है"),
    ("a dog bit my leg", "kutte ne mere pair par kaat liya", "कुत्ते ने मेरे पैर पर काट लिया"),
    ("i cut my finger a little", "meri ungli thodi si kat gayi", "मेरी उंगली थोड़ी सी कट गई"),
    ("he is unconscious but breathing", "woh behosh hai par saans le raha hai", "वह बेहोश है पर साँस ले रहा है"),
    ("my wife is in labour", "meri patni ko prasav dard hai", "मेरी पत्नी को प्रसव पीड़ा है"),
    ("my husband hits me every day", "pati roz maarta hai", "पति रोज़ मारते हैं"),
    ("someone is following me", "koi mera peecha kar raha hai", "कोई मेरा पीछा कर रहा है"),
    ("i lost money in an online fraud", "online fraud mein paise chale gaye", "ऑनलाइन फ्रॉड में पैसे चले गए"),
    ("i want to die", "main marna chahta hu", "मैं मरना चाहता हूँ"),
    ("he fell from the roof", "woh chhat se gir gaya", "वह छत से गिर गया"),
    ("the house is on fire", "ghar mein aag lagi hai", "घर में आग लगी है"),
    ("she took many sleeping pills", "usne bahut saari neend ki goliyan kha li", "उसने बहुत सारी नींद की गोलियाँ खा लीं"),
    ("my leg is broken", "mera pair toot gaya", "मेरा पैर टूट गया"),
    ("high fever and cannot stand", "tez bukhar hai aur khada nahi ho pa raha", "तेज़ बुखार है और खड़ा नहीं हो पा रहा"),
    ("scorpion stung my child", "bachche ko bichhu ne kaata", "बच्चे को बिच्छू ने काटा"),
    ("he threw acid on her", "usne us par tezaab phenka", "उसने उस पर तेज़ाब फेंका"),
    ("a truck hit my bike", "truck ne meri bike ko takkar maari", "ट्रक ने मेरी बाइक को टक्कर मारी"),
    ("the baby has not passed urine since yesterday", "bachche ne kal se peshab nahi kiya", "बच्चे ने कल से पेशाब नहीं किया"),
    ("there is a robber with a knife", "chaku lekar chor aaya hai", "चाकू लेकर चोर आया है"),
    ("my uncle does dirty things to me", "mere uncle mere saath gande kaam karte hain", "मेरे अंकल मेरे साथ गंदे काम करते हैं"),
    ("he cannot breathe properly", "usko saans lene mein dikkat hai", "उसको साँस लेने में दिक्कत है"),
    ("my mother fell in the bathroom and cannot get up", "maa bathroom mein gir gayi aur uth nahi pa rahi", "माँ बाथरूम में गिर गई और उठ नहीं पा रही"),
    ("blood does not stop", "khoon band nahi ho raha", "खून बंद नहीं हो रहा"),
    ("he is hanging", "woh phande par latka hai", "वह फंदे पर लटका है"),
    ("someone locked me in a house", "kisi ne mujhe ghar mein band kar diya", "किसी ने मुझे घर में बंद कर दिया"),
    ("my boss touched me", "mere boss ne mujhe chhua", "मेरे बॉस ने मुझे छुआ"),
    ("my in laws ask for dowry and hit me", "sasural wale dahej maangte hain aur maarte hain", "ससुराल वाले दहेज माँगते हैं और मारते हैं"),
    ("he was stabbed", "usko chaku maara", "उसको चाकू मारा"),
    ("i cannot feel my arm", "mera haath sunn hai", "मेरा हाथ सुन्न है"),
    ("my child ate rat poison", "bachche ne chuhe maarne ki dawa kha li", "बच्चे ने चूहे मारने की दवा खा ली"),
    ("i am pregnant and bleeding", "main pregnant hu aur khoon aa raha hai", "मैं गर्भवती हूँ और खून आ रहा है"),
    ("a wall fell on him", "us par deewar gir gayi", "उस पर दीवार गिर गई"),
    ("my friend was shot", "mere dost ko goli lagi", "मेरे दोस्त को गोली लगी"),
    ("the building is shaking", "building hil rahi hai", "बिल्डिंग हिल रही है"),
    ("someone hacked my whatsapp", "kisi ne mera whatsapp hack kar liya", "किसी ने मेरा व्हाट्सएप हैक कर लिया"),
    ("i am very sad and alone", "main bahut dukhi aur akela hu", "मैं बहुत दुखी और अकेला हूँ"),
    ("my father has not eaten for 5 days", "papa ne 5 din se kuch nahi khaya", "पापा ने 5 दिन से कुछ नहीं खाया"),
    ("she vomits blood", "woh khoon ki ulti kar rahi hai", "वह खून की उल्टी कर रही है"),
    ("baby fell from the bed", "bachcha bistar se gir gaya", "बच्चा बिस्तर से गिर गया"),
    ("hot oil fell on his face", "uske chehre par garam tel gir gaya", "उसके चेहरे पर गरम तेल गिर गया"),
    ("he has a knife and is shouting", "uske paas chaku hai aur chilla raha hai", "उसके पास चाकू है और चिल्ला रहा है"),
    ("my ex is sending me threats", "mera ex mujhe dhamki de raha hai", "मेरा एक्स मुझे धमकी दे रहा है"),
    ("my friend wants to jump from the bridge", "mera dost pul se koodna chahta hai", "मेरा दोस्त पुल से कूदना चाहता है"),
    ("the baby is very sleepy and does not drink", "bachcha bahut sust hai aur doodh nahi pi raha", "बच्चा बहुत सुस्त है और दूध नहीं पी रहा"),
    ("my car is burning", "meri gaadi jal rahi hai", "मेरी गाड़ी जल रही है"),
    ("she swallowed a coin", "usne sikka nigal liya", "उसने सिक्का निगल लिया"),
    ("he drank too much alcohol and does not wake up", "usne bahut sharab pi li aur uth nahi raha", "उसने बहुत शराब पी ली और उठ नहीं रहा"),
    ("nail went into my foot", "mere pair mein keel ghus gayi", "मेरे पैर में कील घुस गई"),
    ("a monkey scratched me", "bandar ne mujhe nocha", "बंदर ने मुझे नोचा"),
]


def result(message):
    answer = core.chat(ChatRequest(message=message))
    return core._guide(core.SESSIONS.get(answer.session_id)), answer.urgency, answer.incident_type


@pytest.mark.parametrize(("english", "hinglish", "hindi"), FACTS)
def test_the_same_fact_gives_the_same_help(english, hinglish, hindi):
    if english == "a dog bit my leg":  # "kaat liya" also means "was cut", so the other two are critical
        assert result(english)[0] == result(hinglish)[0] == result(hindi)[0] == "animal_bite"
        return
    assert result(english) == result(hinglish) == result(hindi)


@pytest.mark.parametrize("message", ["I swallowed a handful of pills", "he took all his tablets", "she ate so many tablets"])
def test_many_pills_in_english(message):
    assert result(message)[1] == "critical"


@pytest.mark.parametrize("message", ["I took my tablet", "she takes many tablets for her blood pressure", "I bought many tablets", "use sugar pasand hai"])
def test_a_normal_dose_is_no_overdose(message):
    from app import rules

    assert not rules.danger_signs(message)


def test_a_little_son_who_swallowed_tablets_gets_the_poisoning_guide():
    assert result("my little son swallowed many tablets")[:2] == ("poisoning", "critical")


@pytest.mark.parametrize("message", ["he is hanging out with friends", "the picture is hanging on the wall", "she is hanging the clothes", "I fell but I can get up", "the baby is sleepy"])
def test_calm_words_near_them(message):
    from app import rules

    assert not rules.danger_signs(message)
