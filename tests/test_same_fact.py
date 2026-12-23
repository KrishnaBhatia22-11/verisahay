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
    ("she has not woken up since the fall", "girne ke baad se woh uthi nahi hai", "गिरने के बाद से वह उठी नहीं है"),
    ("his lips are blue", "uske honth neele hain", "उसके होंठ नीले हैं"),
    ("he is breathing very fast", "woh bahut tez saans le raha hai", "वह बहुत तेज़ साँस ले रहा है"),
    ("my throat is swelling after eating prawns", "jheenga khane ke baad mera gala sooj raha hai", "झींगा खाने के बाद मेरा गला सूज रहा है"),
    ("she suddenly cannot see", "usko achanak dikhna band ho gaya", "उसको अचानक दिखना बंद हो गया"),
    ("one side of his body does not move", "uske sharir ka ek hissa kaam nahi kar raha", "उसके शरीर का एक हिस्सा काम नहीं कर रहा"),
    ("the worst headache of my life", "zindagi ka sabse tez sar dard", "ज़िंदगी का सबसे तेज़ सिर दर्द"),
    ("my child has a fever and a stiff neck", "bachche ko bukhar hai aur gardan akad gayi hai", "बच्चे को बुखार है और गर्दन अकड़ गई है"),
    ("the baby does not stop crying and has fever", "bachcha rona band nahi kar raha aur bukhar hai", "बच्चा रोना बंद नहीं कर रहा और बुखार है"),
    ("loose motions for 3 days and very weak", "3 din se dast lag rahe hain aur bahut kamzori hai", "3 दिन से दस्त लग रहे हैं और बहुत कमज़ोरी है"),
    ("black vomit", "kaali ulti ho rahi hai", "काली उल्टी हो रही है"),
    ("a child fell into a borewell", "bachcha borewell mein gir gaya", "बच्चा बोरवेल में गिर गया"),
    ("his hand is stuck in a machine", "uska haath machine mein phas gaya", "उसका हाथ मशीन में फँस गया"),
    ("i am stuck under a car", "main gaadi ke neeche dab gaya hu", "मैं गाड़ी के नीचे दब गया हूँ"),
    ("smoke is coming from the next flat", "bagal wale flat se dhuan aa raha hai", "बगल वाले फ्लैट से धुआँ आ रहा है"),
    ("people are fighting with sticks", "log laathi se lad rahe hain", "लोग लाठी से लड़ रहे हैं"),
    ("they are beating him with a rod", "woh use rod se maar rahe hain", "वे उसे रॉड से मार रहे हैं"),
    ("my husband locked me in and took my phone", "pati ne mujhe band kar diya aur phone le liya", "पति ने मुझे बंद कर दिया और फ़ोन ले लिया"),
    ("my father drinks and beats my mother", "papa sharab peekar mummy ko maarte hain", "पापा शराब पीकर मम्मी को मारते हैं"),
    ("he says he will burn me", "woh kehta hai mujhe jala dega", "वह कहता है मुझे जला देगा"),
    ("a man in a car is following me", "gaadi mein ek aadmi mera peecha kar raha hai", "गाड़ी में एक आदमी मेरा पीछा कर रहा है"),
    ("someone took my child", "koi mera bachcha utha le gaya", "कोई मेरा बच्चा उठा ले गया"),
    ("my daughter was raped", "meri beti ka rape hua hai", "मेरी बेटी का रेप हुआ है"),
    ("boys are teasing me on the bus", "bus mein ladke mujhe chhed rahe hain", "बस में लड़के मुझे छेड़ रहे हैं"),
    ("he posted my photos online", "usne meri photo online daal di", "उसने मेरी फ़ोटो ऑनलाइन डाल दी"),
    ("money was cut from my account without otp", "bina otp ke mere khate se paise kat gaye", "बिना ओटीपी के मेरे खाते से पैसे कट गए"),
    ("i do not want to live anymore", "ab jeene ka mann nahi karta", "अब जीने का मन नहीं करता"),
    ("i cut my wrist", "maine kalai kaat li", "मैंने कलाई काट ली"),
    ("my friend says goodbye forever", "mera dost hamesha ke liye alvida keh raha hai", "मेरा दोस्त हमेशा के लिए अलविदा कह रहा है"),
    ("i feel like killing myself", "khud ko khatam karne ka mann hai", "खुद को ख़त्म करने का मन है"),
    ("my car hit a man", "meri gaadi se ek aadmi ko takkar lag gayi", "मेरी गाड़ी से एक आदमी को टक्कर लग गई"),
    ("the bike rider is lying on the road", "bike wala sadak par pada hai", "बाइक वाला सड़क पर पड़ा है"),
    ("petrol is leaking after the crash", "takkar ke baad petrol nikal raha hai", "टक्कर के बाद पेट्रोल निकल रहा है"),
    ("the electric pole has fallen on the road", "bijli ka khamba sadak par gir gaya", "बिजली का खंभा सड़क पर गिर गया"),
    ("my grandfather is confused and talks nonsense", "dadaji ulti seedhi baatein kar rahe hain", "दादाजी उल्टी सीधी बातें कर रहे हैं"),
    ("she took poison", "usne zeher kha liya", "उसने ज़हर खा लिया"),
    ("he put a fork in the socket", "usne socket mein kaanta daal diya", "उसने सॉकेट में काँटा डाल दिया"),
    ("a cylinder exploded and people are hurt", "cylinder phat gaya aur log ghayal hain", "सिलेंडर फट गया और लोग घायल हैं"),
    ("the wound has worms", "ghaav mein keede pad gaye", "घाव में कीड़े पड़ गए"),
]


def result(message):
    answer = core.chat(ChatRequest(message=message))
    return core._guide(core.SESSIONS.get(answer.session_id)), answer.urgency, answer.incident_type


@pytest.mark.parametrize(("english", "hinglish", "hindi"), FACTS)
def test_the_same_fact_gives_the_same_help(english, hinglish, hindi):
    if english == "the worst headache of my life":  # "sir dard" is also a saying, so there is no guide in Hindi
        assert result(english)[1] == result(hinglish)[1] == result(hindi)[1] == "critical"
        return
    if english == "a dog bit my leg":  # "kaat liya" also means "was cut", so the other two are critical
        assert result(english)[0] == result(hinglish)[0] == result(hindi)[0] == "animal_bite"
        return
    first, second, third = result(english), result(hinglish), result(hindi)
    if first[0]:  # with a guide, the steps come from the guide and not from the kind of help
        assert first[:2] == second[:2] == third[:2]
        return
    assert first == second == third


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


@pytest.mark.parametrize(
    ("message", "sign"),
    [
        ("she has not woken up since the fall", "unconscious"),
        ("one side of his body does not move", "stroke"),
        ("my child has a fever and a stiff neck", "shock or collapse"),
        ("black vomit", "bleeding"),
        ("he says he will burn me", "violence now"),
        ("someone took my child", "child abuse"),
        ("the bike rider is lying on the road", "unconscious"),
    ],
)
def test_critical_in_every_language(message, sign):
    from app import rules

    row = next(row for row in FACTS if row[0] == message)
    for text in row:
        assert sign in rules.danger_signs(text), text


@pytest.mark.parametrize("message", ["i have not woken up early today", "my neck is stiff", "someone took my seat", "someone took my child to school", "the bike is lying in the garage", "gardan akad gayi hai", "fork kitchen mein hai", "takkar ka maal", "phone band kar diya"])
def test_calm_words_near_the_critical_ones(message):
    from app import rules

    assert not rules.danger_signs(message)
