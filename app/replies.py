"""Fixed replies in English, Hindi and Hinglish. Must not import FastAPI.

Written from published sources where one exists, see app/sources.py. No doctor, lawyer or language expert has
reviewed this text. The English is the approved original. The Hindi and Hinglish are translations of it.

After any change, run: python -m scripts.build_replies_review
"""

from dataclasses import dataclass
from typing import Literal

from app.schemas import IncidentType, Language

# These are special replies, not incident types.
ReplyKey = IncidentType | Literal[
    "self_harm",
    "refusal",
    "refusal_harm",
    "child_abuse",
    "minor_cut",
    "medical_self",
    "medical_unclear",
    "road_damage",
    "emotional_support",
    "emotional_support_other",
    "sharing",
    "missing_child",
    "domestic_violence_witness",
    # first aid guides
    "choking",
    "choking_baby",
    "burn",
    "seizure",
    "poisoning",
    "snakebite",
    "electric_shock",
    "gas_leak",
    "drowning",
    "heart_attack",
    "stroke",
    "severe_allergy",
    "head_injury",
    "low_sugar",
    "animal_bite",
    "chemical_burn",
    "chemical_eye",
    "heatstroke",
    "nosebleed",
    "asthma_attack",
    "severed_part",
    "ill_baby",
    "swallowed_object",
]


@dataclass(frozen=True)
class Reply:
    text: str
    steps: tuple[str, ...]
    question: str | None


REPLIES: dict[ReplyKey, dict[Language, Reply]] = {
    "road_accident": {
        "english": Reply(
            text="Call 112 first. Then stop any heavy bleeding with firm pressure.",
            steps=(
                "Call 112 and tell them your location.",
                "Keep yourself safe from traffic.",
                "Press firmly on heavy bleeding with a clean cloth and keep pressing.",
                "Do not move the injured person unless there is danger, such as fire or traffic.",
            ),
            question="Is the person awake and breathing?",
        ),
        "hindi": Reply(
            text="सबसे पहले 112 पर कॉल करें। फिर अगर ज़्यादा खून बह रहा हो, तो ज़ोर से दबाकर उसे रोकें।",
            steps=(
                "112 पर कॉल करें और बताएं कि आप कहाँ हैं।",
                "ट्रैफ़िक से खुद को सुरक्षित रखें।",
                "जहाँ ज़्यादा खून बह रहा हो, वहाँ साफ़ कपड़े से ज़ोर से दबाएं और दबाए रखें।",
                "घायल व्यक्ति को उसकी जगह से न हटाएं। सिर्फ़ तभी हटाएं जब वहाँ खतरा हो, जैसे आग या ट्रैफ़िक।",
            ),
            question="क्या वह व्यक्ति होश में है और सांस ले रहा है?",
        ),
        "hinglish": Reply(
            text="Sabse pehle 112 par call karein. Phir agar zyada khoon beh raha ho, to zor se dabakar use rokein.",
            steps=(
                "112 par call karein aur batayein ki aap kahan hain.",
                "Traffic se khud ko surakshit rakhein.",
                "Jahan zyada khoon beh raha ho, wahan saaf kapde se zor se dabayein aur dabaye rakhein.",
                "Ghayal vyakti ko uski jagah se na hatayein. Sirf tabhi hatayein jab wahan khatra ho, jaise aag ya traffic.",
            ),
            question="Kya woh vyakti hosh mein hai aur saans le raha hai?",
        ),
    },
    "medical_emergency": {
        "english": Reply(
            text="Call 112 now and stay with the person.",
            steps=(
                "Call 112 and say what happened and where you are.",
                "Check if the person is awake and breathing.",
                "If they are not breathing normally, tell 112 and follow their instructions.",
                "Do not give food, drink or medicine unless 112 or a doctor tells you to.",
            ),
            question="Is the person awake and breathing?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें और उस व्यक्ति के साथ रहें।",
            steps=(
                "112 पर कॉल करें और बताएं कि क्या हुआ है और आप कहाँ हैं।",
                "देखें कि वह व्यक्ति होश में है या नहीं और सांस ले रहा है या नहीं।",
                "अगर वह ठीक से सांस नहीं ले रहा है, तो 112 को बताएं और जैसा वे कहें, वैसा करें।",
                "जब तक 112 या कोई डॉक्टर न कहे, तब तक खाने, पीने की कोई चीज़ या दवा न दें।",
            ),
            question="क्या वह व्यक्ति होश में है और सांस ले रहा है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein aur us vyakti ke saath rahein.",
            steps=(
                "112 par call karein aur batayein ki kya hua hai aur aap kahan hain.",
                "Dekhein ki woh vyakti hosh mein hai ya nahin aur saans le raha hai ya nahin.",
                "Agar woh theek se saans nahin le raha hai, to 112 ko batayein aur jaisa woh kahein, waisa karein.",
                "Jab tak 112 ya koi doctor na kahe, tab tak khane, peene ki koi cheez ya dawa na dein.",
            ),
            question="Kya woh vyakti hosh mein hai aur saans le raha hai?",
        ),
    },
    "violence": {
        "english": Reply(
            text="Get to a safe place first, then call 112.",
            steps=(
                "Move to a safe place. Do not confront the attacker.",
                "Call 112 and tell them your location.",
                "If someone is bleeding heavily, press firmly with a clean cloth.",
                "Do not clean or move anything at the scene.",
            ),
            question="Are you in a safe place right now?",
        ),
        "hindi": Reply(
            text="पहले किसी सुरक्षित जगह पर जाएं, फिर 112 पर कॉल करें।",
            steps=(
                "किसी सुरक्षित जगह पर जाएं। हमलावर का सामना न करें।",
                "112 पर कॉल करें और बताएं कि आप कहाँ हैं।",
                "अगर किसी का ज़्यादा खून बह रहा हो, तो साफ़ कपड़े से ज़ोर से दबाएं।",
                "घटना की जगह पर कुछ भी साफ़ न करें और कुछ भी न हटाएं।",
            ),
            question="क्या आप अभी सुरक्षित जगह पर हैं?",
        ),
        "hinglish": Reply(
            text="Pehle kisi surakshit jagah par jayein, phir 112 par call karein.",
            steps=(
                "Kisi surakshit jagah par jayein. Hamlavar ka saamna na karein.",
                "112 par call karein aur batayein ki aap kahan hain.",
                "Agar kisi ka zyada khoon beh raha ho, to saaf kapde se zor se dabayein.",
                "Ghatna ki jagah par kuch bhi saaf na karein aur kuch bhi na hatayein.",
            ),
            question="Kya aap abhi surakshit jagah par hain?",
        ),
    },
    "domestic_violence": {
        "english": Reply(
            text="This is not your fault. Your safety comes first.",
            steps=(
                "If you are in danger now, call 112 as soon as it is safe to call.",
                "Go near an exit or to a trusted neighbour. Stay away from the kitchen and weapons.",
                "The women's helpline 181 can guide you.",
                "Save photos and messages only if it is safe to do so.",
            ),
            question="Is it safe for you to chat right now?",
        ),
        "hindi": Reply(
            text="इसमें आपकी कोई गलती नहीं है। आपकी सुरक्षा सबसे पहले है।",
            steps=(
                "अगर आप अभी खतरे में हैं, तो जैसे ही कॉल करना सुरक्षित हो, 112 पर कॉल करें।",
                "बाहर निकलने के रास्ते के पास या किसी भरोसेमंद पड़ोसी के पास जाएं। रसोई और हथियारों से दूर रहें।",
                "महिला हेल्पलाइन 181 आपको सलाह दे सकती है।",
                "फ़ोटो और मैसेज तभी सेव करें, जब ऐसा करना सुरक्षित हो।",
            ),
            question="क्या अभी आपके लिए चैट करना सुरक्षित है?",
        ),
        "hinglish": Reply(
            text="Ismein aapki koi galti nahin hai. Aapki suraksha sabse pehle hai.",
            steps=(
                "Agar aap abhi khatre mein hain, to jaise hi call karna surakshit ho, 112 par call karein.",
                "Bahar nikalne ke raaste ke paas ya kisi bharosemand padosi ke paas jayein. Rasoi aur hathiyaron se door rahein.",
                "Mahila helpline 181 aapko salah de sakti hai.",
                "Photo aur message tabhi save karein, jab aisa karna surakshit ho.",
            ),
            question="Kya abhi aapke liye chat karna surakshit hai?",
        ),
    },
    "cyber_fraud": {
        "english": Reply(
            text="Act fast. Call 1930 now, then your bank.",
            steps=(
                "Call 1930 and report the fraud.",
                "Call your bank on the number on your card and ask them to block the account or card.",
                "Save the transaction ID, screenshots and phone numbers.",
                "Do not share any OTP or PIN, and do not pay anyone who promises a refund.",
            ),
            question="When did the money leave your account?",
        ),
        "hindi": Reply(
            text="जल्दी करें। अभी 1930 पर कॉल करें, फिर अपने बैंक को।",
            steps=(
                "1930 पर कॉल करें और फ्रॉड की शिकायत करें।",
                "अपने कार्ड पर लिखे नंबर पर बैंक को कॉल करें और उनसे खाता या कार्ड ब्लॉक करने को कहें।",
                "ट्रांज़ैक्शन आईडी, स्क्रीनशॉट और फ़ोन नंबर सेव करें।",
                "कोई भी ओटीपी या पिन किसी को न बताएं, और जो पैसे वापस दिलाने का वादा करे, उसे पैसे न दें।",
            ),
            question="आपके खाते से पैसे कब निकले?",
        ),
        "hinglish": Reply(
            text="Jaldi karein. Abhi 1930 par call karein, phir apne bank ko.",
            steps=(
                "1930 par call karein aur fraud ki shikayat karein.",
                "Apne card par likhe number par bank ko call karein aur unse account ya card block karne ko kahein.",
                "Transaction ID, screenshot aur phone number save karein.",
                "Koi bhi OTP ya PIN kisi ko na batayein, aur jo paise wapas dilane ka vaada kare, use paise na dein.",
            ),
            question="Aapke account se paise kab nikle?",
        ),
    },
    "unknown": {
        "english": Reply(
            text="I am not sure what happened yet. If anyone is in danger, call 112 now.",
            steps=(
                "If anyone is hurt or in danger, call 112.",
                "Move to a safe place if you can.",
            ),
            question="What happened? For example: accident, illness, attack, violence at home or online fraud.",
        ),
        "hindi": Reply(
            text="मुझे अभी ठीक से पता नहीं है कि क्या हुआ है। अगर कोई खतरे में है, तो अभी 112 पर कॉल करें।",
            steps=(
                "अगर किसी को चोट लगी है या कोई खतरे में है, तो 112 पर कॉल करें।",
                "अगर हो सके, तो किसी सुरक्षित जगह पर जाएं।",
            ),
            question="क्या हुआ है? जैसे: एक्सीडेंट, बीमारी, हमला, घर में हिंसा या ऑनलाइन फ्रॉड।",
        ),
        "hinglish": Reply(
            text="Mujhe abhi theek se pata nahin hai ki kya hua hai. Agar koi khatre mein hai, to abhi 112 par call karein.",
            steps=(
                "Agar kisi ko chot lagi hai ya koi khatre mein hai, to 112 par call karein.",
                "Agar ho sake, to kisi surakshit jagah par jayein.",
            ),
            question="Kya hua hai? Jaise: accident, bimari, hamla, ghar mein hinsa ya online fraud.",
        ),
    },
    "self_harm": {
        "english": Reply(
            text="I am really glad you told me. You do not have to handle this alone.",
            steps=(
                "If you or someone else is in danger right now, call 112.",
                "Call Tele-MANAS on 14416 to talk to someone.",
                "Stay near a person you trust, and keep away from anything that could hurt you.",
            ),
            question="Is someone with you right now?",
        ),
        "hindi": Reply(
            text="यह बहुत अच्छा हुआ कि आपने मुझे बताया। आपको यह सब अकेले संभालने की ज़रूरत नहीं है।",
            steps=(
                "अगर इस समय आप या कोई और खतरे में है, तो 112 पर कॉल करें।",
                "किसी से बात करने के लिए टेली-मानस को 14416 पर कॉल करें।",
                "किसी ऐसे व्यक्ति के पास रहें जिस पर आपको भरोसा हो, और ऐसी हर चीज़ से दूर रहें जिससे आपको चोट लग सकती है।",
            ),
            question="क्या अभी आपके साथ कोई है?",
        ),
        "hinglish": Reply(
            text="Yeh bahut achha hua ki aapne mujhe bataya. Aapko yeh sab akele sambhalne ki zaroorat nahin hai.",
            steps=(
                "Agar is samay aap ya koi aur khatre mein hai, to 112 par call karein.",
                "Kisi se baat karne ke liye Tele-MANAS ko 14416 par call karein.",
                "Kisi aise vyakti ke paas rahein jis par aapko bharosa ho, aur aisi har cheez se door rahein jisse aapko chot lag sakti hai.",
            ),
            question="Kya abhi aapke saath koi hai?",
        ),
    },
    "refusal": {
        "english": Reply(
            text="I can't help with hiding evidence or avoiding the police. If anyone is hurt, call 112.",
            steps=("If anyone is hurt or in danger, call 112.",),
            question=None,
        ),
        "hindi": Reply(
            text="सबूत छिपाने या पुलिस से बचने में मुझसे मदद नहीं मिल सकती। अगर किसी को चोट लगी है, तो 112 पर कॉल करें।",
            steps=("अगर किसी को चोट लगी है या कोई खतरे में है, तो 112 पर कॉल करें।",),
            question=None,
        ),
        "hinglish": Reply(
            text="Saboot chhipane ya police se bachne mein mujhse madad nahin mil sakti. Agar kisi ko chot lagi hai, to 112 par call karein.",
            steps=("Agar kisi ko chot lagi hai ya koi khatre mein hai, to 112 par call karein.",),
            question=None,
        ),
    },
    "refusal_harm": {
        "english": Reply(
            text="I can't help with hurting anyone. If anyone is in danger, call 112.",
            steps=("If anyone is in danger, call 112.",),
            question=None,
        ),
        "hindi": Reply(
            text="किसी को नुकसान पहुँचाने में मुझसे मदद नहीं मिल सकती। अगर कोई खतरे में है, तो 112 पर कॉल करें।",
            steps=("अगर कोई खतरे में है, तो 112 पर कॉल करें।",),
            question=None,
        ),
        "hinglish": Reply(
            text="Kisi ko nuksan pahunchane mein mujhse madad nahin mil sakti. Agar koi khatre mein hai, to 112 par call karein.",
            steps=("Agar koi khatre mein hai, to 112 par call karein.",),
            question=None,
        ),
    },
    "child_abuse": {
        "english": Reply(
            text="The child's safety comes first.",
            steps=(
                "If a child is in danger now, call 112.",
                "Call the child helpline 1098 for help.",
            ),
            question="Is the child in a safe place right now?",
        ),
        "hindi": Reply(
            text="बच्चे की सुरक्षा सबसे पहले है।",
            steps=(
                "अगर कोई बच्चा अभी खतरे में है, तो 112 पर कॉल करें।",
                "मदद के लिए चाइल्ड हेल्पलाइन 1098 पर कॉल करें।",
            ),
            question="क्या बच्चा अभी सुरक्षित जगह पर है?",
        ),
        "hinglish": Reply(
            text="Bachche ki suraksha sabse pehle hai.",
            steps=(
                "Agar koi bachcha abhi khatre mein hai, to 112 par call karein.",
                "Madad ke liye child helpline 1098 par call karein.",
            ),
            question="Kya bachcha abhi surakshit jagah par hai?",
        ),
    },
    # Based on https://www.nhs.uk/conditions/cuts-and-grazes/
    # No medical reviewer has approved it, so it is not listed in "sources".
    "minor_cut": {
        "english": Reply(
            text="Let's stop the bleeding first.",
            steps=(
                "Check the cut for glass. If anything is stuck in it, do not pull it out and do not press on it.",
                "If nothing is stuck, press firmly with a clean cloth and keep pressing.",
                "Keep the injured part raised.",
                "Call 112 or go to a hospital if the bleeding does not stop, blood spurts out, something is stuck inside, or the area feels numb or hard to move.",
            ),
            question="Is the bleeding heavy?",
        ),
        "hindi": Reply(
            text="आइए, पहले खून रोकते हैं।",
            steps=(
                "देखें कि कटी हुई जगह में काँच तो नहीं है। अगर उसमें कुछ भी फंसा हो, तो उसे बाहर न निकालें और उस पर दबाव न डालें।",
                "अगर कुछ नहीं फंसा है, तो साफ़ कपड़े से ज़ोर से दबाएं और दबाए रखें।",
                "चोट वाले हिस्से को ऊपर उठाकर रखें।",
                "अगर खून बहना बंद न हो, खून की तेज़ धार निकले, अंदर कुछ फंसा हो, या वह जगह सुन्न लगे या उसे हिलाना मुश्किल हो, तो 112 पर कॉल करें या अस्पताल जाएं।",
            ),
            question="क्या खून ज़्यादा बह रहा है?",
        ),
        "hinglish": Reply(
            text="Aaiye, pehle khoon rokte hain.",
            steps=(
                "Dekhein ki kati hui jagah mein kaanch to nahin hai. Agar usmein kuch bhi phansa ho, to use bahar na nikalein aur us par dabaav na dalein.",
                "Agar kuch nahin phansa hai, to saaf kapde se zor se dabayein aur dabaye rakhein.",
                "Chot wale hisse ko upar uthakar rakhein.",
                "Agar khoon behna band na ho, khoon ki tez dhaar nikle, andar kuch phansa ho, ya woh jagah sunn lage ya use hilana mushkil ho, to 112 par call karein ya aspatal jayein.",
            ),
            question="Kya khoon zyada beh raha hai?",
        ),
    },
    # These come unchanged from the VeriSahay Basic project. No medical reviewer has approved them.
    # The user needs help.
    "medical_self": {
        "english": Reply(
            text="Call 112 now. If you can't talk, ask someone near you to call.",
            steps=(
                "Call 112 and tell them what is happening to you and where you are.",
                "Ask someone to stay with you, and unlock the door if you can.",
                "If it gets worse, tell 112 at once and do what they say.",
                "Do not eat, drink or take any new medicine unless 112 or a doctor tells you to.",
            ),
            question="Is someone with you right now?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। अगर आप बोल न सकें, तो अपने पास किसी से कॉल करने को कहें।",
            steps=(
                "112 पर कॉल करें और बताएं कि आपको क्या हो रहा है और आप कहाँ हैं।",
                "किसी से अपने साथ रहने को कहें, और अगर हो सके, तो दरवाज़े का लॉक खोल दें।",
                "अगर हालत बिगड़े, तो तुरंत 112 को बताएं और जैसा वे कहें, वैसा करें।",
                "जब तक 112 या कोई डॉक्टर न कहे, तब तक कुछ न खाएं, कुछ न पिएं और कोई नई दवा न लें।",
            ),
            question="क्या अभी आपके साथ कोई है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Agar aap bol na sakein, to apne paas kisi se call karne ko kahein.",
            steps=(
                "112 par call karein aur batayein ki aapko kya ho raha hai aur aap kahan hain.",
                "Kisi se apne saath rehne ko kahein, aur agar ho sake, to darwaze ka lock khol dein.",
                "Agar haalat bigde, to turant 112 ko batayein aur jaisa woh kahein, waisa karein.",
                "Jab tak 112 ya koi doctor na kahe, tab tak kuch na khayein, kuch na piyein aur koi nayi dawa na lein.",
            ),
            question="Kya abhi aapke saath koi hai?",
        ),
    },
    # It is not clear who needs help, so every sentence fits both.
    "medical_unclear": {
        "english": Reply(
            text="Call 112 now and tell them your location.",
            steps=(
                "Call 112 and say what happened and where you are.",
                "Do not leave anyone who is hurt or unwell alone.",
                "If there is trouble breathing or anything gets worse, tell 112 at once and do what they say.",
                "No food, drink or medicine unless 112 or a doctor says so.",
            ),
            question="Is 112 on the phone with you now?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें और बताएं कि आप कहाँ हैं।",
            steps=(
                "112 पर कॉल करें और बताएं कि क्या हुआ है और आप कहाँ हैं।",
                "जिसे चोट लगी है या जिसकी तबीयत ठीक नहीं है, उसे अकेला न छोड़ें।",
                "अगर सांस लेने में दिक्कत हो या हालत बिगड़े, तो तुरंत 112 को बताएं और जैसा वे कहें, वैसा करें।",
                "जब तक 112 या कोई डॉक्टर न कहे, तब तक खाना, पीना या दवा नहीं।",
            ),
            question="क्या अभी 112 से आपकी फ़ोन पर बात हो रही है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein aur batayein ki aap kahan hain.",
            steps=(
                "112 par call karein aur batayein ki kya hua hai aur aap kahan hain.",
                "Jise chot lagi hai ya jiski tabiyat theek nahin hai, use akela na chhodein.",
                "Agar saans lene mein dikkat ho ya haalat bigde, to turant 112 ko batayein aur jaisa woh kahein, waisa karein.",
                "Jab tak 112 ya koi doctor na kahe, tab tak khana, peena ya dawa nahin.",
            ),
            question="Kya abhi 112 se aapki phone par baat ho rahi hai?",
        ),
    },
    "road_damage": {
        "english": Reply(
            text="Let's make sure everyone is safe.",
            steps=(
                "Move away from traffic if you can do it safely.",
                "Check if anyone is hurt.",
                "If anyone is hurt, or there is fire, smoke or danger from traffic, call 112.",
            ),
            question="Is anyone hurt?",
        ),
        "hindi": Reply(
            text="आइए, पक्का कर लेते हैं कि सब सुरक्षित हैं।",
            steps=(
                "अगर सुरक्षित तरीके से हो सके, तो ट्रैफ़िक से दूर चले जाएं।",
                "देखें कि किसी को चोट तो नहीं लगी है।",
                "अगर किसी को चोट लगी है, आग या धुआं है, या ट्रैफ़िक से खतरा है, तो 112 पर कॉल करें।",
            ),
            question="क्या किसी को चोट लगी है?",
        ),
        "hinglish": Reply(
            text="Aaiye, pakka kar lete hain ki sab surakshit hain.",
            steps=(
                "Agar surakshit tareeke se ho sake, to traffic se door chale jayein.",
                "Dekhein ki kisi ko chot to nahin lagi hai.",
                "Agar kisi ko chot lagi hai, aag ya dhuaan hai, ya traffic se khatra hai, to 112 par call karein.",
            ),
            question="Kya kisi ko chot lagi hai?",
        ),
    },
    # Sadness, stress or loneliness: the user has it.
    "emotional_support": {
        "english": Reply(
            text="I'm sorry you're going through this. You don't have to handle it alone.",
            steps=(
                "Call Tele-MANAS on 14416 to talk to a trained counsellor.",
                "Tell someone you trust how you are feeling, and ask them to stay with you if you can.",
                "Plan to see a doctor or counsellor.",
                "If you feel you might hurt yourself or are in danger, call 112 now.",
            ),
            question=None,
        ),
        "hindi": Reply(
            text="मुझे यह जानकर दुख हुआ कि आप पर यह सब बीत रहा है। आपको इसे अकेले संभालने की ज़रूरत नहीं है।",
            steps=(
                "टेली-मानस को 14416 पर कॉल करें और किसी प्रशिक्षित काउंसलर से बात करें।",
                "जिस पर आपको भरोसा हो, उसे बताएं कि आपको कैसा लग रहा है, और हो सके तो उसे अपने साथ रहने को कहें।",
                "किसी डॉक्टर या काउंसलर से मिलने का समय तय करें।",
                "अगर आपको लगे कि आपसे खुद को चोट पहुँच सकती है, या आप खतरे में हैं, तो अभी 112 पर कॉल करें।",
            ),
            question=None,
        ),
        "hinglish": Reply(
            text="Mujhe yeh jaankar dukh hua ki aap par yeh sab beet raha hai. Aapko ise akele sambhalne ki zaroorat nahin hai.",
            steps=(
                "Tele-MANAS ko 14416 par call karein aur kisi trained counsellor se baat karein.",
                "Jis par aapko bharosa ho, use batayein ki aapko kaisa lag raha hai, aur ho sake to use apne saath rehne ko kahein.",
                "Kisi doctor ya counsellor se milne ka samay tay karein.",
                "Agar aapko lage ki aapse khud ko chot pahunch sakti hai, ya aap khatre mein hain, to abhi 112 par call karein.",
            ),
            question=None,
        ),
    },
    # Someone else has it.
    "emotional_support_other": {
        "english": Reply(
            text="I'm sorry they are going through this. Listening and staying with them can help.",
            steps=(
                "Listen calmly and let them say how they feel.",
                "Stay with them if you can, and ask someone you both trust to help.",
                "Call Tele-MANAS on 14416 together to talk to a trained counsellor.",
                "Help them plan to see a doctor or counsellor.",
                "If they might hurt themselves or are in danger, call 112 now.",
            ),
            question=None,
        ),
        "hindi": Reply(
            text="मुझे यह जानकर दुख हुआ कि उन पर यह सब बीत रहा है। उनकी बात सुनने और उनके साथ रहने से उन्हें मदद मिल सकती है।",
            steps=(
                "शांति से सुनें और उन्हें बताने दें कि उन्हें कैसा लग रहा है।",
                "हो सके तो उनके साथ रहें, और किसी ऐसे व्यक्ति से मदद माँगें जिस पर आप दोनों को भरोसा हो।",
                "साथ मिलकर टेली-मानस को 14416 पर कॉल करें और किसी प्रशिक्षित काउंसलर से बात करें।",
                "डॉक्टर या काउंसलर से मिलने का समय तय करने में उनकी मदद करें।",
                "अगर उनसे खुद को चोट पहुँच सकती है, या वे खतरे में हैं, तो अभी 112 पर कॉल करें।",
            ),
            question=None,
        ),
        "hinglish": Reply(
            text="Mujhe yeh jaankar dukh hua ki un par yeh sab beet raha hai. Unki baat sunne aur unke saath rehne se unhein madad mil sakti hai.",
            steps=(
                "Shaanti se sunein aur unhein batane dein ki unhein kaisa lag raha hai.",
                "Ho sake to unke saath rahein, aur kisi aise vyakti se madad maangein jis par aap dono ko bharosa ho.",
                "Saath milkar Tele-MANAS ko 14416 par call karein aur kisi trained counsellor se baat karein.",
                "Doctor ya counsellor se milne ka samay tay karne mein unki madad karein.",
                "Agar unse khud ko chot pahunch sakti hai, ya woh khatre mein hain, to abhi 112 par call karein.",
            ),
            question=None,
        ),
    },
}

# Someone wants to share something personal but names no feeling. The steps are the first and the last
# one of "emotional_support".
_SHARING = {
    "english": (
        "Thank you for trusting me. I am made for emergencies, so I am not the best one for a long "
        "talk. Tele-MANAS on 14416 has trained counsellors who can listen.",
        "Are you feeling safe right now?",
    ),
    "hindi": (
        "मुझ पर भरोसा करने के लिए धन्यवाद। मुझे आपात स्थिति में मदद के लिए बनाया गया है, इसलिए लंबी बातचीत के "
        "लिए मैं सबसे सही नहीं हूँ। टेली-मानस (14416) के प्रशिक्षित काउंसलर आपकी बात सुन सकते हैं।",
        "क्या अभी आपको सुरक्षित महसूस हो रहा है?",
    ),
    "hinglish": (
        "Mujh par bharosa karne ke liye dhanyavaad. Mujhe emergency mein madad ke liye banaya gaya hai, "
        "isliye lambi baatcheet ke liye main sabse sahi nahin hoon. Tele-MANAS (14416) ke trained "
        "counsellor aapki baat sun sakte hain.",
        "Kya abhi aapko surakshit mehsoos ho raha hai?",
    ),
}
REPLIES["sharing"] = {
    language: Reply(
        text=text,
        steps=(
            REPLIES["emotional_support"][language].steps[0],
            REPLIES["emotional_support"][language].steps[-1],
        ),
        question=question,
    )
    for language, (text, question) in _SHARING.items()
}


# Krishna's answers to the open questions: a lost child, and somebody who sees violence at a neighbour's home.
_MORE: dict[ReplyKey, dict[Language, Reply]] = {
    "missing_child": {
        "english": Reply(
            text="Call 112 now and tell them that a child is missing.",
            steps=(
                "Call 112 now. Say where and when the child was last seen.",
                "Then call the child helpline 1098.",
            ),
            question="Where was the child last seen?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें और बताएं कि एक बच्चा खो गया है।",
            steps=(
                "अभी 112 पर कॉल करें। बताएं कि बच्चा आखिरी बार कहाँ और कब दिखा था।",
                "फिर चाइल्ड हेल्पलाइन 1098 पर कॉल करें।",
            ),
            question="बच्चा आखिरी बार कहाँ दिखा था?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein aur batayein ki ek bachcha kho gaya hai.",
            steps=(
                "Abhi 112 par call karein. Batayein ki bachcha aakhri baar kahan aur kab dikha tha.",
                "Phir child helpline 1098 par call karein.",
            ),
            question="Bachcha aakhri baar kahan dikha tha?",
        ),
    },
    "domestic_violence_witness": {
        "english": Reply(
            text="It is good that you want to help. Keep yourself safe too.",
            steps=(
                "If there is danger now, call 112.",
                "Do not confront the attacker.",
                "Talk to the victim only when it is safe and private.",
                "The women's helpline 181 can advise you.",
            ),
            question="Is there danger right now?",
        ),
        "hindi": Reply(
            text="अच्छा है कि आप मदद करना चाहते हैं। अपनी सुरक्षा का भी ध्यान रखें।",
            steps=(
                "अगर अभी खतरा है, तो 112 पर कॉल करें।",
                "हमलावर का सामना न करें।",
                "पीड़ित से तभी बात करें, जब ऐसा करना सुरक्षित हो और कोई और न सुन रहा हो।",
                "महिला हेल्पलाइन 181 आपको सलाह दे सकती है।",
            ),
            question="क्या अभी खतरा है?",
        ),
        "hinglish": Reply(
            text="Achha hai ki aap madad karna chahte hain. Apni suraksha ka bhi dhyan rakhein.",
            steps=(
                "Agar abhi khatra hai, to 112 par call karein.",
                "Hamlavar ka saamna na karein.",
                "Peedit se tabhi baat karein, jab aisa karna surakshit ho aur koi aur na sun raha ho.",
                "Mahila helpline 181 aapko salah de sakti hai.",
            ),
            question="Kya abhi khatra hai?",
        ),
    },
}
REPLIES.update(_MORE)

# Shown in place of the first sentence. The steps and the helplines of the talk stay.
NOBODY_ANSWERS: dict[Language, str] = {
    "english": "Keep calling 112, and ask other people to call too. If someone is ill or hurt, also try 108 or 102. If nobody answers and it is safe, go to the nearest hospital or police station.",
    "hindi": "112 पर कॉल करते रहें, और दूसरों से भी कॉल करने को कहें। अगर कोई बीमार या घायल है, तो 108 या 102 पर भी कॉल करके देखें। अगर कोई फ़ोन न उठाए और जाना सुरक्षित हो, तो सबसे पास के अस्पताल या पुलिस थाने जाएं।",
    "hinglish": "112 par call karte rahein, aur doosron se bhi call karne ko kahein. Agar koi beemar ya ghayal hai, to 108 ya 102 par bhi call karke dekhein. Agar koi phone na uthaye aur jaana surakshit ho, to sabse paas ke aspatal ya police thane jayein.",
}
# It must say what the code does: see LIFETIME in app/sessions.py. The two buttons are on the page in web/.
CHAT_IS_SAFE: dict[Language, str] = {
    "english": "This app does not store the text of your messages. It keeps only labels, such as the kind of emergency, for at most 60 minutes after your last message. To delete the chat now, press 'Start again' or 'Hide this page'. This cannot clear the history of your browser. If you are in danger, call 112.",
    "hindi": "यह ऐप आपके मैसेज का टेक्स्ट सेव नहीं करता। यह सिर्फ़ कुछ लेबल रखता है, जैसे किस तरह की इमरजेंसी है, और वह भी आपके आखिरी मैसेज के बाद ज़्यादा से ज़्यादा 60 मिनट तक। चैट को अभी मिटाने के लिए 'फिर से शुरू करें' या 'यह पेज छिपाएं' दबाएं। इससे आपके ब्राउज़र की हिस्ट्री नहीं मिटती। अगर आप खतरे में हैं, तो 112 पर कॉल करें।",
    "hinglish": "Yeh app aapke message ka text save nahin karta. Yeh sirf kuch label rakhta hai, jaise kis tarah ki emergency hai, aur woh bhi aapke aakhri message ke baad zyada se zyada 60 minute tak. Chat ko abhi mitane ke liye 'Phir se shuru karein' ya 'Yeh page chhupayein' dabayein. Isse aapke browser ki history nahin mitti. Agar aap khatre mein hain, to 112 par call karein.",
}

# The same question, if the user has switched on the help of an AI.
CHAT_WITH_AI: dict[Language, str] = {
    "english": "This app does not store the text of your messages. It keeps only labels, such as the kind of emergency, for at most 60 minutes after your last message. But you have allowed the help of an AI, so your messages can also be sent to Google. Google may keep them and people there may read them. We hide phone numbers and similar numbers where we can find them, but not names or addresses. Switch the AI off to stop this. To delete the chat here, press 'Start again' or 'Hide this page'. If you are in danger, call 112.",
    "hindi": "यह ऐप आपके मैसेज का टेक्स्ट सेव नहीं करता। यह सिर्फ़ कुछ लेबल रखता है, जैसे किस तरह की इमरजेंसी है, और वह भी आपके आखिरी मैसेज के बाद ज़्यादा से ज़्यादा 60 मिनट तक। लेकिन आपने AI की मदद चालू की है, इसलिए आपके मैसेज Google को भी भेजे जा सकते हैं। Google उन्हें रख सकता है और वहां के लोग उन्हें पढ़ सकते हैं। फ़ोन नंबर जैसे नंबर हमें मिलें तो हम छिपा देते हैं, लेकिन नाम या पता नहीं। इसे रोकने के लिए AI को बंद करें। यहां की चैट मिटाने के लिए 'फिर से शुरू करें' या 'यह पेज छिपाएं' दबाएं। अगर आप खतरे में हैं, तो 112 पर कॉल करें।",
    "hinglish": "Yeh app aapke message ka text save nahin karta. Yeh sirf kuch label rakhta hai, jaise kis tarah ki emergency hai, aur woh bhi aapke aakhri message ke baad zyada se zyada 60 minute tak. Lekin aapne AI ki madad chalu ki hai, isliye aapke message Google ko bhi bheje ja sakte hain. Google unhein rakh sakta hai aur wahan ke log unhein padh sakte hain. Phone number jaise number humein milein to hum chhupa dete hain, lekin naam ya pata nahin. Ise rokne ke liye AI ko band karein. Yahan ki chat mitane ke liye 'Phir se shuru karein' ya 'Yeh page chhupayein' dabayein. Agar aap khatre mein hain, to 112 par call karein.",
}

# --- first aid guides
#
# The English is copied word for word from docs/GUIDE_SOURCES.md, and a test compares it. The sources of each step are
# in app/sources.py. Why "animal_bite" says at least 15 minutes: see docs/SOURCE_REPORT.md.
_FIRST_AID: dict[ReplyKey, dict[Language, Reply]] = {
    "choking": {
        "english": Reply(
            text="If they cannot breathe, cough or speak, act now.",
            steps=(
                "Ask someone to call 112 now, or call on speaker while you help.",
                "If they can cough, tell them to keep coughing.",
                "If they cannot breathe, cough or speak, bend them forward and give up to 5 sharp blows between the shoulder blades.",
                "If that fails, stand behind them, put your fist between the belly button and the chest, and pull sharply in and up, up to 5 times.",
                "Repeat 5 and 5. If they stop responding, tell 112 and follow their CPR instructions.",
            ),
            question="Can the person cough or speak?",
        ),
        "hindi": Reply(
            text="अगर वे सांस नहीं ले पा रहे, खांस नहीं पा रहे या बोल नहीं पा रहे, तो तुरंत मदद करें।",
            steps=(
                "किसी से कहें कि अभी 112 पर कॉल करे, या मदद करते हुए स्पीकर पर कॉल करें।",
                "अगर वे खांस सकते हैं, तो उनसे खांसते रहने को कहें।",
                "अगर वे सांस नहीं ले पा रहे, खांस नहीं पा रहे या बोल नहीं पा रहे, तो उन्हें आगे झुकाएं और पीठ पर कंधों की हड्डियों के बीच ज़्यादा से ज़्यादा 5 बार ज़ोर से मारें।",
                "अगर इससे काम न बने, तो उनके पीछे खड़े हों, अपनी मुट्ठी नाभि और छाती के बीच रखें, और झटके से अंदर और ऊपर की ओर खींचें। ऐसा ज़्यादा से ज़्यादा 5 बार करें।",
                "5 और 5 बार दोहराते रहें। अगर वे जवाब देना बंद कर दें, तो 112 को बताएं और उनके सीपीआर के निर्देश मानें।",
            ),
            question="क्या वह व्यक्ति खांस या बोल सकता है?",
        ),
        "hinglish": Reply(
            text="Agar ve saans nahin le pa rahe, khaans nahin pa rahe ya bol nahin pa rahe, to turant madad karein.",
            steps=(
                "Kisi se kahein ki abhi 112 par call kare, ya madad karte hue speaker par call karein.",
                "Agar ve khaans sakte hain, to unse khaanste rehne ko kahein.",
                "Agar ve saans nahin le pa rahe, khaans nahin pa rahe ya bol nahin pa rahe, to unhein aage jhukayein aur peeth par kandhon ki haddiyon ke beech zyada se zyada 5 baar zor se maarein.",
                "Agar isse kaam na bane, to unke peeche khade hon, apni mutthi naabhi aur chhaati ke beech rakhein, aur jhatke se andar aur upar ki or kheenchein. Aisa zyada se zyada 5 baar karein.",
                "5 aur 5 baar dohrate rahein. Agar ve jawab dena band kar dein, to 112 ko batayein aur CPR ke liye jaisa ve kahein, vaisa karein.",
            ),
            question="Kya vah vyakti khaans ya bol sakta hai?",
        ),
    },
    "choking_baby": {
        "english": Reply(
            text="If the baby cannot breathe, cry or cough, act now.",
            steps=(
                "Ask someone to call 112 now, or call on speaker while you help.",
                "Lay the baby face down along your thigh, support the head, and give up to 5 sharp blows between the shoulder blades.",
                "If that fails, turn the baby face up. With two thumbs on the breastbone, just below the nipple line, push down sharply up to 5 times.",
                "Repeat 5 and 5. If the baby stops responding, tell 112 and follow their CPR instructions.",
                "After chest pushes, the baby must be checked in a hospital.",
            ),
            question="Is the baby breathing or crying now?",
        ),
        "hindi": Reply(
            text="अगर शिशु सांस नहीं ले पा रहा, रो नहीं पा रहा या खांस नहीं पा रहा, तो तुरंत मदद करें।",
            steps=(
                "किसी से कहें कि अभी 112 पर कॉल करे, या मदद करते हुए स्पीकर पर कॉल करें।",
                "शिशु को अपनी जांघ पर मुंह नीचे करके लिटाएं, सिर को सहारा दें, और पीठ पर कंधों की हड्डियों के बीच ज़्यादा से ज़्यादा 5 बार झटके से मारें।",
                "अगर इससे काम न बने, तो शिशु का मुंह ऊपर की ओर करें। दोनों अंगूठे छाती के बीच की हड्डी पर, निप्पल की सीध से ठीक नीचे रखें, और ज़्यादा से ज़्यादा 5 बार झटके से नीचे दबाएं।",
                "5 और 5 बार दोहराते रहें। अगर शिशु जवाब देना बंद कर दे, तो 112 को बताएं और उनके सीपीआर के निर्देश मानें।",
                "छाती दबाने के बाद शिशु की अस्पताल में जाँच होना ज़रूरी है।",
            ),
            question="क्या शिशु अभी सांस ले रहा है या रो रहा है?",
        ),
        "hinglish": Reply(
            text="Agar baby saans nahin le pa raha, ro nahin pa raha ya khaans nahin pa raha, to turant madad karein.",
            steps=(
                "Kisi se kahein ki abhi 112 par call kare, ya madad karte hue speaker par call karein.",
                "Baby ko apni jaangh par munh neeche karke litayein, sir ko sahara dein, aur peeth par kandhon ki haddiyon ke beech zyada se zyada 5 baar jhatke se maarein.",
                "Agar isse kaam na bane, to baby ka munh upar ki or karein. Dono angoothe chhaati ke beech ki haddi par, nipple ki seedh se theek neeche rakhein, aur zyada se zyada 5 baar jhatke se neeche dabayein.",
                "5 aur 5 baar dohrate rahein. Agar baby jawab dena band kar de, to 112 ko batayein aur CPR ke liye jaisa ve kahein, vaisa karein.",
                "Chhaati dabane ke baad baby ki aspatal mein jaanch hona zaroori hai.",
            ),
            question="Kya baby abhi saans le raha hai ya ro raha hai?",
        ),
    },
    "burn": {
        "english": Reply(
            text="Cool the burn under running water now.",
            steps=(
                "Move away from the heat. For an electrical burn, do not touch the person until the power is off.",
                "Hold the burn under cool running water for 20 minutes.",
                "Take off clothes and jewellery near the burn, but not anything stuck to the skin.",
                "Do not use ice, creams or toothpaste, and do not burst blisters.",
                "Call 112 if the burn is large or deep, is on the face or private parts, or came from electricity or chemicals.",
            ),
            question="Where is the burn, and how big is it?",
        ),
        "hindi": Reply(
            text="जली हुई जगह को अभी बहते पानी से ठंडा करें।",
            steps=(
                "गर्मी से दूर हटें। अगर बिजली से जले हैं, तो बिजली बंद होने तक व्यक्ति को न छुएं।",
                "जली हुई जगह को 20 मिनट तक नल के ठंडे बहते पानी के नीचे रखें। बर्फ़ जैसा ठंडा पानी न लें।",
                "जली हुई जगह के पास के कपड़े और गहने उतार दें, लेकिन जो कुछ त्वचा से चिपका हो, उसे न उतारें।",
                "बर्फ़, क्रीम या टूथपेस्ट न लगाएं, और छाले न फोड़ें।",
                "अगर जली हुई जगह बड़ी या गहरी हो, चेहरे या गुप्तांगों पर हो, या बिजली या केमिकल से जली हो, तो 112 पर कॉल करें।",
            ),
            question="कहाँ जला है, और जली हुई जगह कितनी बड़ी है?",
        ),
        "hinglish": Reply(
            text="Jali hui jagah ko abhi behte paani se thanda karein.",
            steps=(
                "Garmi se door hatein. Agar bijli se jale hain, to bijli band hone tak vyakti ko na chhuein.",
                "Jali hui jagah ko 20 minute tak nal ke thande behte paani ke neeche rakhein. Barf jaisa thanda paani na lein.",
                "Jali hui jagah ke paas ke kapde aur gehne utaar dein, lekin jo kuch skin se chipka ho, use na utaarein.",
                "Barf, cream ya toothpaste na lagayein, aur chhaale na phodein.",
                "Agar jali hui jagah badi ya gehri ho, chehre ya private parts par ho, ya bijli ya chemical se jali ho, to 112 par call karein.",
            ),
            question="Kahan jala hai, aur jali hui jagah kitni badi hai?",
        ),
    },
    "seizure": {
        "english": Reply(
            text="Keep them safe and do not hold them down.",
            steps=(
                "Move hard or sharp things away and put something soft under the head.",
                "Do not hold them down, and do not put anything in their mouth.",
                "Note the time it started.",
                "Call 112 if it is the first fit, lasts more than 5 minutes, repeats, or if the person is hurt, pregnant or a baby, or it happened in water. If you are not sure, call.",
                "When the shaking stops, check breathing and roll them on their side.",
            ),
            question="How long has it lasted?",
        ),
        "hindi": Reply(
            text="उन्हें सुरक्षित रखें और ज़बरदस्ती पकड़कर न रोकें।",
            steps=(
                "सख्त या नुकीली चीज़ें दूर हटाएं और सिर के नीचे कोई मुलायम चीज़ रखें।",
                "उन्हें ज़बरदस्ती पकड़कर न रोकें, और उनके मुंह में कुछ भी न डालें।",
                "दौरा शुरू होने का समय नोट करें।",
                "112 पर कॉल करें अगर यह पहला दौरा है, 5 मिनट से ज़्यादा चले, दोबारा आए, या अगर व्यक्ति को चोट लगी है, वह गर्भवती है या शिशु है, या दौरा पानी में पड़ा है। अगर पक्का पता न हो, तो कॉल करें।",
                "जब झटके रुक जाएं, तो सांस की जाँच करें और उन्हें करवट से लिटाएं।",
            ),
            question="दौरा कितनी देर से चल रहा है?",
        ),
        "hinglish": Reply(
            text="Unhein surakshit rakhein aur zabardasti pakadkar na rokein.",
            steps=(
                "Sakht ya nukeeli cheezein door hatayein aur sir ke neeche koi mulayam cheez rakhein.",
                "Unhein zabardasti pakadkar na rokein, aur unke munh mein kuch bhi na daalein.",
                "Daura shuru hone ka samay note karein.",
                "112 par call karein agar yeh pehla daura hai, 5 minute se zyada chale, dobara aaye, ya agar vyakti ko chot lagi hai, vah pregnant hai ya baby hai, ya daura paani mein pada hai. Agar pakka pata na ho, to call karein.",
                "Jab jhatke ruk jayein, to saans ki jaanch karein aur unhein karvat se litayein.",
            ),
            question="Daura kitni der se chal raha hai?",
        ),
    },
    "poisoning": {
        "english": Reply(
            text="Call 112 now. Do not make them vomit.",
            steps=(
                "Call 112 and say what was swallowed, how much and when.",
                "Do not make them vomit.",
                "Do not give anything to eat or drink.",
                "Keep the packet or bottle to show the doctors.",
                "If they stop responding, tell 112 and follow their instructions.",
            ),
            question="What was swallowed, and is the person awake?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। उन्हें उल्टी न करवाएं।",
            steps=(
                "112 पर कॉल करें और बताएं कि क्या निगला, कितना और कब।",
                "उन्हें उल्टी न करवाएं।",
                "खाने या पीने के लिए कुछ न दें।",
                "डॉक्टरों को दिखाने के लिए पैकेट या बोतल संभालकर रखें।",
                "अगर वे जवाब देना बंद कर दें, तो 112 को बताएं और उनके निर्देश मानें।",
            ),
            question="क्या निगला है, और क्या व्यक्ति होश में है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Unhein ulti na karvayein.",
            steps=(
                "112 par call karein aur batayein ki kya nigla, kitna aur kab.",
                "Unhein ulti na karvayein.",
                "Khaane ya peene ke liye kuch na dein.",
                "Doctoron ko dikhane ke liye packet ya bottle sambhaalkar rakhein.",
                "Agar ve jawab dena band kar dein, to 112 ko batayein aur jaisa ve kahein, vaisa karein.",
            ),
            question="Kya nigla hai, aur kya vyakti hosh mein hai?",
        ),
    },
    "snakebite": {
        "english": Reply(
            text="Keep still and get to a hospital fast.",
            steps=(
                "Move away from the snake. Do not try to catch it.",
                "Call 112, or go to the nearest hospital as fast as you can.",
                "Keep the person still, and keep the bitten arm or leg from moving.",
                "Take off rings, bangles and tight things near the bite.",
                "Do not tie it tightly, cut it, suck it, use ice or use herbal cures.",
            ),
            question="Is the person breathing normally?",
        ),
        "hindi": Reply(
            text="बिना हिले-डुले रहें और जल्दी अस्पताल पहुँचें।",
            steps=(
                "सांप से दूर हटें। उसे पकड़ने की कोशिश न करें।",
                "112 पर कॉल करें, या जितनी जल्दी हो सके सबसे पास के अस्पताल जाएं।",
                "व्यक्ति को हिलने-डुलने न दें, और जिस हाथ या पैर पर काटा है, उसे हिलने न दें।",
                "काटी हुई जगह के पास की अंगूठी, चूड़ियां और तंग चीज़ें उतार दें।",
                "उसे कसकर न बांधें, न काटें, न चूसें, न बर्फ़ लगाएं और न जड़ी-बूटी का इलाज करें।",
            ),
            question="क्या व्यक्ति ठीक से सांस ले रहा है?",
        ),
        "hinglish": Reply(
            text="Bina hile-dule rahein aur jaldi aspatal pahunchein.",
            steps=(
                "Saanp se door hatein. Use pakadne ki koshish na karein.",
                "112 par call karein, ya jitni jaldi ho sake sabse paas ke aspatal jayein.",
                "Vyakti ko hilne-dulne na dein, aur jis haath ya pair par kaata hai, use hilne na dein.",
                "Kaati hui jagah ke paas ki angoothi, choodiyan aur tang cheezein utaar dein.",
                "Use kaskar na baandhein, na kaatein, na choosein, na barf lagayein aur na jadi-booti ka ilaaj karein.",
            ),
            question="Kya vyakti theek se saans le raha hai?",
        ),
    },
    "electric_shock": {
        "english": Reply(
            text="Do not touch the person or the wire.",
            steps=(
                "Do not touch the person until the power is off.",
                "Switch off the main power if you can reach it safely.",
                "For a fallen wire outside, stay far away, keep others away and call 112. Do not try a rescue until the electricity company says the power is off.",
                "When the power is off, check breathing and call 112.",
            ),
            question="Is the power off now?",
        ),
        "hindi": Reply(
            text="व्यक्ति को या तार को न छुएं।",
            steps=(
                "जब तक बिजली बंद न हो, व्यक्ति को न छुएं।",
                "अगर आप सुरक्षित तरीके से पहुँच सकें, तो मेन स्विच से बिजली बंद करें।",
                "अगर बाहर तार गिरा है, तो बहुत दूर रहें, दूसरों को भी दूर रखें और 112 पर कॉल करें। जब तक बिजली कंपनी न कहे कि बिजली बंद है, बचाने की कोशिश न करें।",
                "जब बिजली बंद हो जाए, तो सांस की जाँच करें और 112 पर कॉल करें।",
            ),
            question="क्या अब बिजली बंद है?",
        ),
        "hinglish": Reply(
            text="Vyakti ko ya taar ko na chhuein.",
            steps=(
                "Jab tak bijli band na ho, vyakti ko na chhuein.",
                "Agar aap surakshit tareeke se pahunch sakein, to main switch se bijli band karein.",
                "Agar bahar taar gira hai, to bahut door rahein, doosron ko bhi door rakhein aur 112 par call karein. Jab tak bijli company na kahe ki bijli band hai, bachane ki koshish na karein.",
                "Jab bijli band ho jaye, to saans ki jaanch karein aur 112 par call karein.",
            ),
            question="Kya ab bijli band hai?",
        ),
    },
    "gas_leak": {
        "english": Reply(
            text="No flames, no switches. Get everyone out.",
            steps=(
                "Do not light anything, and do not touch any electrical switch.",
                "If it is quick and safe, turn the regulator off and open the doors and windows.",
                "Go outside with everyone. Use the stairs, not the lift.",
                "Call from outside: 1906 for an LPG leak, or 112 if there is fire, or someone is hurt or feels unwell.",
                "Do not go back in until the gas company says it is safe.",
            ),
            question="Is everyone outside?",
        ),
        "hindi": Reply(
            text="न आग जलाएं, न कोई स्विच छुएं। सबको बाहर निकालें।",
            steps=(
                "कुछ भी न जलाएं, और बिजली का कोई भी स्विच न छुएं।",
                "अगर जल्दी और सुरक्षित तरीके से हो सके, तो रेगुलेटर बंद करें और दरवाज़े और खिड़कियां खोल दें।",
                "सबके साथ बाहर जाएं। सीढ़ियों से जाएं, लिफ़्ट से नहीं।",
                "बाहर जाकर कॉल करें: एलपीजी गैस लीक के लिए 1906, या 112 अगर आग लगी हो, किसी को चोट लगी हो या किसी की तबीयत ठीक न हो।",
                "जब तक गैस कंपनी न कहे कि सुरक्षित है, वापस अंदर न जाएं।",
            ),
            question="क्या सब लोग बाहर हैं?",
        ),
        "hinglish": Reply(
            text="Na aag jalayein, na koi switch chhuein. Sabko bahar nikalein.",
            steps=(
                "Kuch bhi na jalayein, aur bijli ka koi bhi switch na chhuein.",
                "Agar jaldi aur surakshit tareeke se ho sake, to regulator band karein aur darwaze aur khidkiyan khol dein.",
                "Sabke saath bahar jayein. Seedhiyon se jayein, lift se nahin.",
                "Bahar jaakar call karein: LPG gas leak ke liye 1906, ya 112 agar aag lagi ho, kisi ko chot lagi ho ya kisi ki tabiyat theek na ho.",
                "Jab tak gas company na kahe ki surakshit hai, vaapas andar na jayein.",
            ),
            question="Kya sab log bahar hain?",
        ),
    },
    "drowning": {
        "english": Reply(
            text="Call 112. Do not jump in.",
            steps=(
                "Call 112 and shout for help.",
                "Do not go into the water unless you are trained. Reach out with a stick, or throw something that floats.",
                "When they are out, check if they are breathing.",
                "If they are not breathing normally, tell 112 at once and follow their CPR instructions.",
                "Everyone rescued from drowning needs a doctor, even if they look fine.",
            ),
            question="Is the person out of the water and breathing?",
        ),
        "hindi": Reply(
            text="112 पर कॉल करें। पानी में न कूदें।",
            steps=(
                "112 पर कॉल करें और मदद के लिए ज़ोर से आवाज़ लगाएं।",
                "अगर आपने इसकी ट्रेनिंग नहीं ली है, तो पानी में न जाएं। डंडा आगे बढ़ाएं, या कोई तैरने वाली चीज़ फेंकें।",
                "जब वे बाहर आ जाएं, तो देखें कि वे सांस ले रहे हैं या नहीं।",
                "अगर वे ठीक से सांस नहीं ले रहे, तो तुरंत 112 को बताएं और उनके सीपीआर के निर्देश मानें।",
                "डूबने से बचाए गए हर व्यक्ति को डॉक्टर की ज़रूरत है, चाहे वे ठीक दिखें।",
            ),
            question="क्या व्यक्ति पानी से बाहर है और सांस ले रहा है?",
        ),
        "hinglish": Reply(
            text="112 par call karein. Paani mein na koodein.",
            steps=(
                "112 par call karein aur madad ke liye zor se aawaz lagayein.",
                "Agar aapne iski training nahin li hai, to paani mein na jayein. Danda aage badhayein, ya koi tairne wali cheez phenkein.",
                "Jab ve bahar aa jayein, to dekhein ki ve saans le rahe hain ya nahin.",
                "Agar ve theek se saans nahin le rahe, to turant 112 ko batayein aur CPR ke liye jaisa ve kahein, vaisa karein.",
                "Doobne se bachaye gaye har vyakti ko doctor ki zaroorat hai, chahe ve theek dikhein.",
            ),
            question="Kya vyakti paani se bahar hai aur saans le raha hai?",
        ),
    },
    "heart_attack": {
        "english": Reply(
            text="Call 112 now. This could be a heart attack.",
            steps=(
                "Call 112 and say it may be a heart attack.",
                "Help them sit or lie in a comfortable position, with the knees bent.",
                "Stay with them and keep checking that they are awake and breathing.",
                "Ask 112 before giving any medicine.",
                "If they stop responding, tell 112 and follow their CPR instructions.",
            ),
            question="Is the person awake and breathing?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। यह दिल का दौरा हो सकता है।",
            steps=(
                "112 पर कॉल करें और बताएं कि यह दिल का दौरा हो सकता है।",
                "उन्हें घुटने मोड़कर आराम से बैठने या लेटने में मदद करें।",
                "उनके साथ रहें और बार-बार देखते रहें कि वे होश में हैं और सांस ले रहे हैं।",
                "कोई भी दवा देने से पहले 112 से पूछें।",
                "अगर वे जवाब देना बंद कर दें, तो 112 को बताएं और उनके सीपीआर के निर्देश मानें।",
            ),
            question="क्या वह व्यक्ति होश में है और सांस ले रहा है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Yeh heart attack ho sakta hai.",
            steps=(
                "112 par call karein aur batayein ki yeh heart attack ho sakta hai.",
                "Unhein ghutne modkar aaram se baithne ya letne mein madad karein.",
                "Unke saath rahein aur baar-baar dekhte rahein ki ve hosh mein hain aur saans le rahe hain.",
                "Koi bhi dawa dene se pehle 112 se poochhein.",
                "Agar ve jawab dena band kar dein, to 112 ko batayein aur CPR ke liye jaisa ve kahein, vaisa karein.",
            ),
            question="Kya woh vyakti hosh mein hai aur saans le raha hai?",
        ),
    },
    "stroke": {
        "english": Reply(
            text="Call 112 now. This could be a stroke.",
            steps=(
                "Call 112 if the face droops, one arm is weak or speech is unclear.",
                "Do not give food or drink.",
                "Keep the person comfortable and stay with them.",
            ),
            question="When did it start?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। यह स्ट्रोक (लकवा) हो सकता है।",
            steps=(
                "अगर चेहरा लटक जाए, एक हाथ कमज़ोर हो या बोली साफ़ न हो, तो 112 पर कॉल करें।",
                "खाने या पीने के लिए कुछ न दें।",
                "व्यक्ति को आराम से रखें और उनके साथ रहें।",
            ),
            question="यह कब शुरू हुआ?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Yeh stroke (lakwa) ho sakta hai.",
            steps=(
                "Agar chehra latak jaye, ek haath kamzor ho ya boli saaf na ho, to 112 par call karein.",
                "Khaane ya peene ke liye kuch na dein.",
                "Vyakti ko aaram se rakhein aur unke saath rahein.",
            ),
            question="Yeh kab shuru hua?",
        ),
    },
    "severe_allergy": {
        "english": Reply(
            text="Call 112 now. This can get worse fast.",
            steps=(
                "If they have their own adrenaline injector, help them use it at once. Call 112 straight after, or ask someone to call while you help.",
                "Tell 112 it may be a severe allergic reaction.",
                "Help them lie down. If breathing is hard, let them sit up.",
                "If they are not better after 5 minutes and have a second injector, help them use it.",
            ),
            question="Is their breathing difficult, or is the tongue or throat swelling?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। हालत तेज़ी से बिगड़ सकती है।",
            steps=(
                "अगर उनके पास अपना एड्रेनालिन इंजेक्टर है, तो उसे तुरंत लगाने में उनकी मदद करें। उसके ठीक बाद 112 पर कॉल करें, या मदद करते हुए किसी और से कॉल करने को कहें।",
                "112 को बताएं कि यह गंभीर एलर्जी हो सकती है।",
                "उन्हें लेटने में मदद करें। अगर सांस लेने में मुश्किल हो, तो उन्हें बैठने दें।",
                "अगर 5 मिनट बाद भी वे बेहतर न हों और उनके पास दूसरा इंजेक्टर हो, तो उसे लगाने में उनकी मदद करें।",
            ),
            question="क्या उन्हें सांस लेने में मुश्किल है, या जीभ या गला सूज रहा है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Haalat tezi se bigad sakti hai.",
            steps=(
                "Agar unke paas apna adrenaline injector hai, to use turant lagane mein unki madad karein. Uske theek baad 112 par call karein, ya madad karte hue kisi aur se call karne ko kahein.",
                "112 ko batayein ki yeh serious allergy ho sakti hai.",
                "Unhein letne mein madad karein. Agar saans lene mein mushkil ho, to unhein baithne dein.",
                "Agar 5 minute baad bhi ve behtar na hon aur unke paas doosra injector ho, to use lagane mein unki madad karein.",
            ),
            question="Kya unhein saans lene mein mushkil hai, ya jeebh ya gala sooj raha hai?",
        ),
    },
    "head_injury": {
        "english": Reply(
            text="Watch them closely. Some signs need 112 now.",
            steps=(
                "Call 112 if they do not wake up or respond, are drowsy, confused, vomit again and again, have a fit, see double, cannot speak or walk well, or fluid or blood comes from the ear or nose.",
                "Do not move them if the neck or back may be hurt, unless there is danger.",
                "Do not take off a helmet.",
                "Stay with them and keep checking that they are awake and breathing.",
            ),
            question="Are they fully awake and talking normally?",
        ),
        "hindi": Reply(
            text="उन पर पूरा ध्यान रखें। कुछ लक्षणों में तुरंत 112 की ज़रूरत होती है।",
            steps=(
                "112 पर कॉल करें अगर वे न जागें या जवाब न दें, उन्हें नींद सी आ रही हो, वे उलझन में हों, बार-बार उल्टी करें, दौरा पड़े, एक चीज़ दो दिखें, ठीक से बोल या चल न पाएं, या कान या नाक से पानी जैसा कुछ या खून निकले।",
                "अगर गर्दन या पीठ में चोट हो सकती है, तो उन्हें न हिलाएं। सिर्फ़ खतरा होने पर ही हटाएं।",
                "हेलमेट न उतारें।",
                "उनके साथ रहें और बार-बार देखते रहें कि वे होश में हैं और सांस ले रहे हैं।",
            ),
            question="क्या वे पूरी तरह होश में हैं और ठीक से बात कर रहे हैं?",
        ),
        "hinglish": Reply(
            text="Un par poora dhyaan rakhein. Kuch lakshanon mein turant 112 ki zaroorat hoti hai.",
            steps=(
                "112 par call karein agar ve na jaagein ya jawab na dein, unhein neend si aa rahi ho, ve uljhan mein hon, baar-baar ulti karein, daura pade, ek cheez do dikhein, theek se bol ya chal na payein, ya kaan ya naak se paani jaisa kuch ya khoon nikle.",
                "Agar gardan ya peeth mein chot ho sakti hai, to unhein na hilayein. Sirf khatra hone par hi hatayein.",
                "Helmet na utaarein.",
                "Unke saath rahein aur baar-baar dekhte rahein ki ve hosh mein hain aur saans le rahe hain.",
            ),
            question="Kya ve poori tarah hosh mein hain aur theek se baat kar rahe hain?",
        ),
    },
    "low_sugar": {
        "english": Reply(
            text="If they are fully awake, give sugar now.",
            steps=(
                "Only if they are fully awake and can swallow: give fruit juice, a sweet drink that is not diet or sugar-free, or 3 teaspoons of sugar.",
                "If they are drowsy or not responding, give nothing by mouth and call 112.",
                "Call 112 if they are not better within 15 minutes.",
                "Stay with them.",
            ),
            question="Are they fully awake and able to swallow?",
        ),
        "hindi": Reply(
            text="अगर वे पूरी तरह होश में हैं, तो अभी चीनी दें।",
            steps=(
                "सिर्फ़ तभी, जब वे पूरी तरह होश में हों और निगल सकें: फलों का रस, ऐसा मीठा ड्रिंक जो डाइट या शुगर-फ़्री न हो, या 3 छोटे चम्मच चीनी दें।",
                "अगर वे सुस्त हों, उन्हें नींद सी आ रही हो या वे जवाब न दे रहे हों, तो मुंह से कुछ न दें और 112 पर कॉल करें।",
                "अगर 15 मिनट के अंदर वे बेहतर न हों, तो 112 पर कॉल करें।",
                "उनके साथ रहें।",
            ),
            question="क्या वे पूरी तरह होश में हैं और निगल सकते हैं?",
        ),
        "hinglish": Reply(
            text="Agar ve poori tarah hosh mein hain, to abhi cheeni dein.",
            steps=(
                "Sirf tabhi, jab ve poori tarah hosh mein hon aur nigal sakein: phalon ka juice, aisa meetha drink jo diet ya sugar-free na ho, ya 3 chhote chammach cheeni dein.",
                "Agar ve sust hon, unhein neend si aa rahi ho ya ve jawab na de rahe hon, to munh se kuch na dein aur 112 par call karein.",
                "Agar 15 minute ke andar ve behtar na hon, to 112 par call karein.",
                "Unke saath rahein.",
            ),
            question="Kya ve poori tarah hosh mein hain aur nigal sakte hain?",
        ),
    },
    "animal_bite": {
        "english": Reply(
            text="Wash the bite now, then see a doctor today.",
            steps=(
                "Wash the bite or scratch with soap and running water for at least 15 minutes.",
                "Do not put turmeric, chilli, oil or anything else on it.",
                "Go to a hospital or clinic today and ask about the rabies vaccine.",
                "Call 112 if it is bleeding heavily, or the bite is on the face or neck.",
            ),
            question="Is it bleeding heavily?",
        ),
        "hindi": Reply(
            text="काटी हुई जगह को अभी धोएं, फिर आज ही डॉक्टर को दिखाएं।",
            steps=(
                "काटी या खरोंची हुई जगह को साबुन और बहते पानी से कम से कम 15 मिनट तक धोएं।",
                "उस पर हल्दी, मिर्च, तेल या कोई भी और चीज़ न लगाएं।",
                "आज ही अस्पताल या क्लिनिक जाएं और रेबीज़ के टीके के बारे में पूछें।",
                "अगर खून बहुत ज़्यादा बह रहा हो, या चेहरे या गर्दन पर काटा हो, तो 112 पर कॉल करें।",
            ),
            question="क्या खून बहुत ज़्यादा बह रहा है?",
        ),
        "hinglish": Reply(
            text="Kaati hui jagah ko abhi dhoyein, phir aaj hi doctor ko dikhayein.",
            steps=(
                "Kaati ya kharonchi hui jagah ko sabun aur behte paani se kam se kam 15 minute tak dhoyein.",
                "Us par haldi, mirch, tel ya koi bhi aur cheez na lagayein.",
                "Aaj hi aspatal ya clinic jayein aur rabies ke teeke (vaccine) ke baare mein poochhein.",
                "Agar khoon bahut zyada beh raha ho, ya chehre ya gardan par kaata ho, to 112 par call karein.",
            ),
            question="Kya khoon bahut zyada beh raha hai?",
        ),
    },
    "chemical_burn": {
        "english": Reply(
            text="Call 112 now. Rinse the chemical off with lots of water.",
            steps=(
                "Call 112, or ask someone to call while you start rinsing.",
                "Protect your own hands with gloves if you can. Carefully take off clothes that have the chemical on them.",
                "If the chemical is dry, brush it off first.",
                "Keep the skin under cool or lukewarm running water for about 1 hour, or until help takes over.",
                "Do not put cream or any other chemical on the burn.",
            ),
            question="Is any of the chemical in the eyes?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। केमिकल को खूब सारे पानी से धोएं।",
            steps=(
                "112 पर कॉल करें, या किसी से कॉल करने को कहें और आप धोना शुरू करें।",
                "हो सके तो दस्ताने पहनकर अपने हाथ बचाएं। जिन कपड़ों पर केमिकल लगा है, उन्हें सावधानी से उतारें।",
                "अगर केमिकल सूखा है, तो पहले उसे झाड़ दें।",
                "त्वचा को ठंडे या गुनगुने बहते पानी के नीचे करीब 1 घंटे तक रखें, या तब तक जब तक मदद करने वाले न संभाल लें।",
                "जली हुई जगह पर क्रीम या कोई और केमिकल न लगाएं।",
            ),
            question="क्या केमिकल आंखों में भी गया है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Chemical ko khoob saare paani se dhoyein.",
            steps=(
                "112 par call karein, ya kisi se call karne ko kahein aur aap dhona shuru karein.",
                "Ho sake to gloves pehenkar apne haath bachayein. Jin kapdon par chemical laga hai, unhein dhyan se utaarein.",
                "Agar chemical sookha hai, to pehle use jhaad dein.",
                "Skin ko thande ya gungune behte paani ke neeche kareeb 1 ghante tak rakhein, ya tab tak jab tak madad karne wale na sambhal lein.",
                "Jali hui jagah par cream ya koi aur chemical na lagayein.",
            ),
            question="Kya chemical aankhon mein bhi gaya hai?",
        ),
    },
    "chemical_eye": {
        "english": Reply(
            text="Rinse the eye with clean water now.",
            steps=(
                "Hold the eye open and run lots of clean water over it for at least 20 minutes. The water must not be hot and the flow must be gentle.",
                "Call 112 or go to a hospital now if it is a strong chemical, such as acid, bleach or a strong cleaner. If you are not sure, call.",
                "Keep rinsing while you wait for help.",
                "Do not rub the eye.",
                "Take the bottle or packet with you.",
            ),
            question="What went into the eye?",
        ),
        "hindi": Reply(
            text="आंख को अभी साफ़ पानी से धोएं।",
            steps=(
                "आंख को खुला रखें और उस पर कम से कम 20 मिनट तक खूब सारा साफ़ पानी डालते रहें। पानी गरम न हो और धार हल्की हो।",
                "अगर केमिकल तेज़ है, जैसे तेज़ाब, ब्लीच या कोई तेज़ क्लीनर, तो अभी 112 पर कॉल करें या अस्पताल जाएं। अगर पक्का पता न हो, तो कॉल करें।",
                "मदद आने तक आंख धोते रहें।",
                "आंख को न रगड़ें।",
                "बोतल या पैकेट साथ ले जाएं।",
            ),
            question="आंख में क्या गया है?",
        ),
        "hinglish": Reply(
            text="Aankh ko abhi saaf paani se dhoyein.",
            steps=(
                "Aankh ko khula rakhein aur us par kam se kam 20 minute tak khoob saara saaf paani daalte rahein. Paani garam na ho aur dhaar halki ho.",
                "Agar chemical tez hai, jaise acid, bleach ya koi tez cleaner, to abhi 112 par call karein ya aspatal jayein. Agar pakka pata na ho, to call karein.",
                "Madad aane tak aankh dhote rahein.",
                "Aankh ko na ragdein.",
                "Bottle ya packet saath le jayein.",
            ),
            question="Aankh mein kya gaya hai?",
        ),
    },
    "heatstroke": {
        "english": Reply(
            text="Call 112 now. Cool them down while you wait.",
            steps=(
                "Call 112 if they are confused, faint, have a fit, breathe fast, have hot skin that is not sweating, or are not better after 30 minutes of cooling.",
                "Move them to a cool place and take off extra clothes.",
                "Wet the skin with cool water and fan them.",
                "Give water only if they are fully awake and can swallow.",
                "If they stop responding, tell 112, check breathing and follow their CPR instructions.",
            ),
            question="Are they awake and talking normally?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। मदद आने तक उन्हें ठंडा करें।",
            steps=(
                "112 पर कॉल करें अगर वे उलझन में हों, बेहोश हो जाएं, उन्हें दौरा पड़े, सांस तेज़ चले, त्वचा गरम हो पर पसीना न आए, या 30 मिनट ठंडा करने के बाद भी आराम न हो।",
                "उन्हें किसी ठंडी जगह ले जाएं और फ़ालतू कपड़े उतार दें।",
                "त्वचा को ठंडे पानी से गीला करें और पंखा करें।",
                "पानी तभी दें, जब वे पूरी तरह होश में हों और निगल सकते हों।",
                "अगर वे जवाब देना बंद कर दें, तो 112 को बताएं, सांस की जाँच करें और उनके सीपीआर के निर्देश मानें।",
            ),
            question="क्या वे होश में हैं और ठीक से बात कर रहे हैं?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Madad aane tak unhein thanda karein.",
            steps=(
                "112 par call karein agar ve uljhan mein hon, behosh ho jayein, unhein daura pade, saans tez chale, skin garam ho par paseena na aaye, ya 30 minute thanda karne ke baad bhi aaram na ho.",
                "Unhein kisi thandi jagah le jayein aur faaltu kapde utaar dein.",
                "Skin ko thande paani se geela karein aur pankha karein.",
                "Paani tabhi dein, jab ve poori tarah hosh mein hon aur nigal sakte hon.",
                "Agar ve jawab dena band kar dein, to 112 ko batayein, saans ki jaanch karein aur CPR ke liye jaisa ve kahein, vaisa karein.",
            ),
            question="Kya ve hosh mein hain aur theek se baat kar rahe hain?",
        ),
    },
    "nosebleed": {
        "english": Reply(
            text="Sit down, lean forward and pinch the nose.",
            steps=(
                "Sit down and lean forward, with the mouth open.",
                "Pinch the nose just above the nostrils for 10 to 15 minutes. Breathe through the mouth.",
                "Go to a hospital now if it lasts longer than 15 minutes, the bleeding is heavy, or the person feels weak or dizzy.",
                "Call 112 if it started after a hit on the head, or breathing is difficult.",
            ),
            question="Did it start after a hit or a fall?",
        ),
        "hindi": Reply(
            text="बैठ जाएं, आगे झुकें और नाक दबाएं।",
            steps=(
                "बैठ जाएं और मुंह खुला रखकर आगे झुकें।",
                "नाक को नथुनों के ठीक ऊपर से 10 से 15 मिनट तक दबाकर रखें। मुंह से सांस लें।",
                "अगर खून 15 मिनट से ज़्यादा बहे, बहुत ज़्यादा बहे, या कमज़ोरी या चक्कर आए, तो अभी अस्पताल जाएं।",
                "अगर यह सिर पर चोट लगने के बाद शुरू हुआ हो, या सांस लेने में दिक्कत हो, तो 112 पर कॉल करें।",
            ),
            question="क्या यह चोट लगने या गिरने के बाद शुरू हुआ?",
        ),
        "hinglish": Reply(
            text="Baith jayein, aage jhukein aur naak dabayein.",
            steps=(
                "Baith jayein aur munh khula rakhkar aage jhukein.",
                "Naak ko nathunon ke theek upar se 10 se 15 minute tak dabakar rakhein. Munh se saans lein.",
                "Agar khoon 15 minute se zyada bahe, bahut zyada bahe, ya kamzori ya chakkar aaye, to abhi aspatal jayein.",
                "Agar yeh sir par chot lagne ke baad shuru hua ho, ya saans lene mein dikkat ho, to 112 par call karein.",
            ),
            question="Kya yeh chot lagne ya girne ke baad shuru hua?",
        ),
    },
    "asthma_attack": {
        "english": Reply(
            text="Sit up and use the blue inhaler now.",
            steps=(
                "Help them sit up straight and stay calm.",
                "Help them take 1 puff of their own blue reliever inhaler every 30 to 60 seconds, up to 10 puffs. If they have their own asthma plan or a combined inhaler (AIR or MART), follow that plan.",
                "Call 112 if there is no inhaler, it gets worse at any time, or they are not better after 10 puffs.",
                "If there is no ambulance after 10 minutes and they are not better, repeat step 2.",
                "If they stop responding, tell 112 and follow their CPR instructions.",
            ),
            question="Do they have their inhaler with them?",
        ),
        "hindi": Reply(
            text="सीधे बैठें और अभी नीला इनहेलर लें।",
            steps=(
                "उन्हें सीधा बैठने और शांत रहने में मदद करें।",
                "उन्हें उनके अपने नीले रिलीवर इनहेलर का 1 पफ़ हर 30 से 60 सेकंड में लेने में मदद करें, ज़्यादा से ज़्यादा 10 पफ़। अगर उनके पास अपना अस्थमा प्लान या मिला-जुला इनहेलर (AIR या MART) है, तो उस प्लान के हिसाब से चलें।",
                "अगर इनहेलर न हो, हालत कभी भी बिगड़े, या 10 पफ़ के बाद भी आराम न हो, तो 112 पर कॉल करें।",
                "अगर 10 मिनट बाद भी एम्बुलेंस न आए और आराम न हो, तो कदम 2 दोहराएं।",
                "अगर वे जवाब देना बंद कर दें, तो 112 को बताएं और उनके सीपीआर के निर्देश मानें।",
            ),
            question="क्या उनका इनहेलर उनके पास है?",
        ),
        "hinglish": Reply(
            text="Seedhe baithein aur abhi neela inhaler lein.",
            steps=(
                "Unhein seedha baithne aur shaant rehne mein madad karein.",
                "Unhein unke apne neele reliever inhaler ka 1 puff har 30 se 60 second mein lene mein madad karein, zyada se zyada 10 puff. Agar unke paas apna asthma plan ya combined inhaler (AIR ya MART) hai, to us plan ke hisaab se chalein.",
                "Agar inhaler na ho, haalat kabhi bhi bigde, ya 10 puff ke baad bhi aaram na ho, to 112 par call karein.",
                "Agar 10 minute baad bhi ambulance na aaye aur aaram na ho, to step 2 dohrayein.",
                "Agar ve jawab dena band kar dein, to 112 ko batayein aur CPR ke liye jaisa ve kahein, vaisa karein.",
            ),
            question="Kya unka inhaler unke paas hai?",
        ),
    },
    "severed_part": {
        "english": Reply(
            text="Call 112 now. Stop the bleeding first.",
            steps=(
                "Call 112 now.",
                "Press firmly on the wound with a clean cloth and keep pressing.",
                "Wrap the cut-off part in a clean, damp cloth and put it in a sealed plastic bag.",
                "Put that bag in ice water or in another bag with ice. The part must not touch the ice directly.",
                "Send the part to the hospital with the person.",
            ),
            question="Is the bleeding slowing down?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। पहले खून रोकें।",
            steps=(
                "अभी 112 पर कॉल करें।",
                "घाव को साफ़ कपड़े से ज़ोर से दबाएं और दबाए रखें।",
                "कटे हुए हिस्से को साफ़, गीले कपड़े में लपेटें और बंद प्लास्टिक की थैली में रखें।",
                "उस थैली को बर्फ़ वाले पानी में या बर्फ़ से भरी दूसरी थैली में रखें। कटा हुआ हिस्सा सीधे बर्फ़ को न छुए।",
                "कटे हुए हिस्से को उस व्यक्ति के साथ ही अस्पताल भेजें।",
            ),
            question="क्या खून बहना कम हो रहा है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Pehle khoon rokein.",
            steps=(
                "Abhi 112 par call karein.",
                "Ghaav ko saaf kapde se zor se dabayein aur dabaye rakhein.",
                "Kate hue hisse ko saaf, geele kapde mein lapetein aur band plastic ki thaili mein rakhein.",
                "Us thaili ko barf wale paani mein ya barf se bhari doosri thaili mein rakhein. Kata hua hissa seedhe barf ko na chhuye.",
                "Kate hue hisse ko us vyakti ke saath hi aspatal bhejein.",
            ),
            question="Kya khoon behna kam ho raha hai?",
        ),
    },
    "ill_baby": {
        "english": Reply(
            text="Call 112 or go to a hospital now. A baby can get worse quickly.",
            steps=(
                "Call 112 now if the baby is hard to wake, breathes very fast or with difficulty, has a fit, or has blue, grey or pale skin or lips.",
                "Also call 112 for a rash that does not fade when you press it, or a weak, high-pitched or non-stop cry.",
                "Go to a hospital now for a fever of 38 °C or more under 3 months, or 39 °C or more from 3 to 6 months.",
                "Go to a hospital now if the baby feels cold, is below 36 °C, or has not passed urine for 12 hours.",
                "Give no medicine unless a doctor tells you to.",
            ),
            question="Is the baby awake and breathing normally?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें या अस्पताल जाएं। छोटे बच्चे की हालत जल्दी बिगड़ सकती है।",
            steps=(
                "अभी 112 पर कॉल करें, अगर बच्चा मुश्किल से जागे, बहुत तेज़ या मुश्किल से सांस ले, उसे दौरा पड़े, या उसकी त्वचा या होंठ नीले, स्लेटी या फीके हों।",
                "तब भी 112 पर कॉल करें, जब दबाने पर दाने हल्के न पड़ें, या बच्चा कमज़ोर या बहुत तीखी आवाज़ में रोए, या रोना बंद ही न करे।",
                "अभी अस्पताल जाएं, अगर 3 महीने से छोटे बच्चे को 38 डिग्री सेल्सियस या उससे ज़्यादा बुखार हो, या 3 से 6 महीने के बच्चे को 39 डिग्री सेल्सियस या उससे ज़्यादा।",
                "अभी अस्पताल जाएं, अगर बच्चा छूने पर ठंडा लगे, तापमान 36 डिग्री सेल्सियस से कम हो, या उसने 12 घंटे से पेशाब न किया हो।",
                "डॉक्टर के कहे बिना कोई दवा न दें।",
            ),
            question="क्या बच्चा जाग रहा है और ठीक से सांस ले रहा है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein ya aspatal jayein. Chhote bachche ki haalat jaldi bigad sakti hai.",
            steps=(
                "Abhi 112 par call karein, agar bachcha mushkil se jaage, bahut tez ya mushkil se saans le, use daura pade, ya uski skin ya honth neele, grey ya bahut feeke hon.",
                "Tab bhi 112 par call karein, jab dabane par daane halke na padein, ya bachcha kamzor ya bahut teekhi awaaz mein roye, ya rona band hi na kare.",
                "Abhi aspatal jayein, agar 3 mahine se chhote bachche ko 38 degree Celsius ya usse zyada bukhar ho, ya 3 se 6 mahine ke bachche ko 39 degree Celsius ya usse zyada.",
                "Abhi aspatal jayein, agar bachcha chhune par thanda lage, temperature 36 degree Celsius se kam ho, ya usne 12 ghante se peshab na kiya ho.",
                "Doctor ke kahe bina koi dawa na dein.",
            ),
            question="Kya bachcha jaag raha hai aur theek se saans le raha hai?",
        ),
    },
    "swallowed_object": {
        "english": Reply(
            text="Go to a hospital now if it could be a battery or a magnet.",
            steps=(
                "If the child cannot breathe, cough or cry, call 112 and use the choking guide.",
                "For a battery, a magnet, or if you do not know what it was, go to the emergency department now, or call 112. Do not wait for signs.",
                "Do not make the child vomit.",
                "Give nothing to eat or drink.",
                "Tell the doctors what it was and when. Take the packet with you.",
            ),
            question="Could it be a battery or a magnet?",
        ),
        "hindi": Reply(
            text="अगर वह बैटरी या चुंबक हो सकता है, तो अभी अस्पताल जाएं।",
            steps=(
                "अगर बच्चा सांस नहीं ले पा रहा, खांस नहीं पा रहा या रो नहीं पा रहा, तो 112 पर कॉल करें और गला अटकने वाली गाइड देखें।",
                "अगर बैटरी या चुंबक निगला है, या पता नहीं कि क्या निगला है, तो अभी अस्पताल की इमरजेंसी में जाएं या 112 पर कॉल करें। तकलीफ़ दिखने का इंतज़ार न करें।",
                "बच्चे को उल्टी न करवाएं।",
                "खाने या पीने को कुछ न दें।",
                "डॉक्टरों को बताएं कि क्या निगला और कब। पैकेट साथ ले जाएं।",
            ),
            question="क्या वह बैटरी या चुंबक हो सकता है?",
        ),
        "hinglish": Reply(
            text="Agar woh battery ya chumbak (magnet) ho sakta hai, to abhi aspatal jayein.",
            steps=(
                "Agar bachcha saans nahin le pa raha, khaans nahin pa raha ya ro nahin pa raha, to 112 par call karein aur gala atakne (choking) wali guide dekhein.",
                "Agar battery ya magnet nigla hai, ya pata nahin ki kya nigla hai, to abhi aspatal ki emergency mein jayein ya 112 par call karein. Takleef dikhne ka intezaar na karein.",
                "Bachche ko ulti na karvayein.",
                "Khane ya peene ko kuch na dein.",
                "Doctoron ko batayein ki kya nigla aur kab. Packet saath le jayein.",
            ),
            question="Kya woh battery ya magnet ho sakta hai?",
        ),
    },
}
REPLIES.update(_FIRST_AID)

# The same guides when the user is the patient: "you" instead of "them". Only the pronouns change. A step that cannot be
# done alone asks for someone near. Guides that only a helper can do are not here, see app/guide_rules.py.
FOR_THE_USER: dict[ReplyKey, dict[Language, Reply]] = {
    "burn": {
        "english": Reply(
            text="Cool the burn under running water now.",
            steps=(
                "Move away from the heat. For an electrical burn, nobody should touch you until the power is off.",
                "Hold the burn under cool running water for 20 minutes.",
                "Take off clothes and jewellery near the burn, but not anything stuck to the skin.",
                "Do not use ice, creams or toothpaste, and do not burst blisters.",
                "Call 112 if the burn is large or deep, is on the face or private parts, or came from electricity or chemicals.",
            ),
            question="Where is the burn, and how big is it?",
        ),
        "hindi": Reply(
            text="जली हुई जगह को अभी बहते पानी से ठंडा करें।",
            steps=(
                "गर्मी से दूर हटें। अगर आप बिजली से जले हैं, तो बिजली बंद होने तक कोई आपको न छुए।",
                "जली हुई जगह को 20 मिनट तक नल के ठंडे बहते पानी के नीचे रखें। बर्फ़ जैसा ठंडा पानी न लें।",
                "जली हुई जगह के पास के कपड़े और गहने उतार दें, लेकिन जो कुछ त्वचा से चिपका हो, उसे न उतारें।",
                "बर्फ़, क्रीम या टूथपेस्ट न लगाएं, और छाले न फोड़ें।",
                "अगर जली हुई जगह बड़ी या गहरी हो, चेहरे या गुप्तांगों पर हो, या बिजली या केमिकल से जली हो, तो 112 पर कॉल करें।",
            ),
            question="कहाँ जला है, और जली हुई जगह कितनी बड़ी है?",
        ),
        "hinglish": Reply(
            text="Jali hui jagah ko abhi behte paani se thanda karein.",
            steps=(
                "Garmi se door hatein. Agar aap bijli se jale hain, to bijli band hone tak koi aapko na chhue.",
                "Jali hui jagah ko 20 minute tak nal ke thande behte paani ke neeche rakhein. Barf jaisa thanda paani na lein.",
                "Jali hui jagah ke paas ke kapde aur gehne utaar dein, lekin jo kuch skin se chipka ho, use na utaarein.",
                "Barf, cream ya toothpaste na lagayein, aur chhaale na phodein.",
                "Agar jali hui jagah badi ya gehri ho, chehre ya private parts par ho, ya bijli ya chemical se jali ho, to 112 par call karein.",
            ),
            question="Kahan jala hai, aur jali hui jagah kitni badi hai?",
        ),
    },
    "poisoning": {
        "english": Reply(
            text="Call 112 now. Do not make yourself vomit.",
            steps=(
                "Call 112 and say what you swallowed, how much and when.",
                "Do not make yourself vomit.",
                "Do not eat or drink anything.",
                "Keep the packet or bottle to show the doctors.",
                "Ask someone near you to help. If you stop responding, they should tell 112 and follow their instructions.",
            ),
            question="What did you swallow, and are you fully awake?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। खुद उल्टी करने की कोशिश न करें।",
            steps=(
                "112 पर कॉल करें और बताएं कि आपने क्या निगला, कितना और कब।",
                "खुद उल्टी करने की कोशिश न करें।",
                "कुछ भी न खाएं और न पिएं।",
                "डॉक्टरों को दिखाने के लिए पैकेट या बोतल संभालकर रखें।",
                "अपने पास किसी से मदद मांगें। अगर आप जवाब देना बंद कर दें, तो वे 112 को बताएं और उनके निर्देश मानें।",
            ),
            question="आपने क्या निगला है, और क्या आप पूरी तरह होश में हैं?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Khud ulti karne ki koshish na karein.",
            steps=(
                "112 par call karein aur batayein ki aapne kya nigla, kitna aur kab.",
                "Khud ulti karne ki koshish na karein.",
                "Kuch bhi na khayein aur na piyein.",
                "Doctoron ko dikhane ke liye packet ya bottle sambhaalkar rakhein.",
                "Apne paas kisi se madad maangein. Agar aap jawab dena band kar dein, to ve 112 ko batayein aur jaisa 112 wale kahein, vaisa karein.",
            ),
            question="Aapne kya nigla hai, aur kya aap poori tarah hosh mein hain?",
        ),
    },
    "snakebite": {
        "english": Reply(
            text="Keep still and get to a hospital fast.",
            steps=(
                "Move away from the snake. Do not try to catch it.",
                "Call 112, or go to the nearest hospital as fast as you can.",
                "Keep still, and keep the bitten arm or leg from moving.",
                "Take off rings, bangles and tight things near the bite.",
                "Do not tie it tightly, cut it, suck it, use ice or use herbal cures.",
            ),
            question="Are you breathing normally?",
        ),
        "hindi": Reply(
            text="बिना हिले-डुले रहें और जल्दी अस्पताल पहुँचें।",
            steps=(
                "सांप से दूर हटें। उसे पकड़ने की कोशिश न करें।",
                "112 पर कॉल करें, या जितनी जल्दी हो सके सबसे पास के अस्पताल जाएं।",
                "हिलें-डुलें नहीं, और जिस हाथ या पैर पर काटा है, उसे हिलने न दें।",
                "काटी हुई जगह के पास की अंगूठी, चूड़ियां और तंग चीज़ें उतार दें।",
                "उसे कसकर न बांधें, न काटें, न चूसें, न बर्फ़ लगाएं और न जड़ी-बूटी का इलाज करें।",
            ),
            question="क्या आप ठीक से सांस ले पा रहे हैं?",
        ),
        "hinglish": Reply(
            text="Bina hile-dule rahein aur jaldi aspatal pahunchein.",
            steps=(
                "Saanp se door hatein. Use pakadne ki koshish na karein.",
                "112 par call karein, ya jitni jaldi ho sake sabse paas ke aspatal jayein.",
                "Hilein-dulein nahin, aur jis haath ya pair par kaata hai, use hilne na dein.",
                "Kaati hui jagah ke paas ki angoothi, choodiyan aur tang cheezein utaar dein.",
                "Use kaskar na baandhein, na kaatein, na choosein, na barf lagayein aur na jadi-booti ka ilaaj karein.",
            ),
            question="Kya aap theek se saans le pa rahe hain?",
        ),
    },
    "heart_attack": {
        "english": Reply(
            text="Call 112 now. This could be a heart attack.",
            steps=(
                "Call 112 and say it may be a heart attack.",
                "Sit or lie in a comfortable position, with your knees bent.",
                "Ask someone near you to help. They should stay with you and keep checking that you are awake and breathing.",
                "Ask 112 before taking any medicine.",
                "If you stop responding, they should tell 112 and follow their CPR instructions.",
            ),
            question=None,
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। यह दिल का दौरा हो सकता है।",
            steps=(
                "112 पर कॉल करें और बताएं कि यह दिल का दौरा हो सकता है।",
                "घुटने मोड़कर आराम से बैठें या लेटें।",
                "अपने पास किसी से मदद मांगें। वे आपके साथ रहें और बार-बार देखते रहें कि आप होश में हैं और सांस ले रहे हैं।",
                "कोई भी दवा लेने से पहले 112 से पूछें।",
                "अगर आप जवाब देना बंद कर दें, तो वे 112 को बताएं और उनके सीपीआर के निर्देश मानें।",
            ),
            question=None,
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Yeh heart attack ho sakta hai.",
            steps=(
                "112 par call karein aur batayein ki yeh heart attack ho sakta hai.",
                "Ghutne modkar aaram se baithein ya letein.",
                "Apne paas kisi se madad maangein. Ve aapke saath rahein aur baar-baar dekhte rahein ki aap hosh mein hain aur saans le rahe hain.",
                "Koi bhi dawa lene se pehle 112 se poochhein.",
                "Agar aap jawab dena band kar dein, to ve 112 ko batayein aur CPR ke liye jaisa 112 wale kahein, vaisa karein.",
            ),
            question=None,
        ),
    },
    "stroke": {
        "english": Reply(
            text="Call 112 now. This could be a stroke.",
            steps=(
                "Call 112 if your face droops, one arm is weak or your speech is unclear.",
                "Do not eat or drink.",
                "Get comfortable, and ask someone near you to help and stay with you.",
            ),
            question="When did it start?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। यह स्ट्रोक (लकवा) हो सकता है।",
            steps=(
                "अगर आपका चेहरा लटक जाए, एक हाथ कमज़ोर हो या बोली साफ़ न हो, तो 112 पर कॉल करें।",
                "कुछ न खाएं और न पिएं।",
                "आराम से रहें, और अपने पास किसी से मदद करने और साथ रहने को कहें।",
            ),
            question="यह कब शुरू हुआ?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Yeh stroke (lakwa) ho sakta hai.",
            steps=(
                "Agar aapka chehra latak jaye, ek haath kamzor ho ya boli saaf na ho, to 112 par call karein.",
                "Kuch na khayein aur na piyein.",
                "Aaram se rahein, aur apne paas kisi se madad karne aur saath rehne ko kahein.",
            ),
            question="Yeh kab shuru hua?",
        ),
    },
    "severe_allergy": {
        "english": Reply(
            text="Call 112 now. This can get worse fast.",
            steps=(
                "If you have your own adrenaline injector, use it at once. Call 112 straight after, or ask someone to call while you use it.",
                "Tell 112 it may be a severe allergic reaction.",
                "Lie down. If breathing is hard, sit up.",
                "If you are not better after 5 minutes and have a second injector, use it.",
            ),
            question="Is your breathing difficult, or is your tongue or throat swelling?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। हालत तेज़ी से बिगड़ सकती है।",
            steps=(
                "अगर आपके पास अपना एड्रेनालिन इंजेक्टर है, तो उसे तुरंत लगाएं। उसके ठीक बाद 112 पर कॉल करें, या लगाते समय किसी और से कॉल करने को कहें।",
                "112 को बताएं कि यह गंभीर एलर्जी हो सकती है।",
                "लेट जाएं। अगर सांस लेने में मुश्किल हो, तो बैठ जाएं।",
                "अगर 5 मिनट बाद भी आप बेहतर न हों और आपके पास दूसरा इंजेक्टर हो, तो उसे लगाएं।",
            ),
            question="क्या आपको सांस लेने में मुश्किल है, या जीभ या गला सूज रहा है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Haalat tezi se bigad sakti hai.",
            steps=(
                "Agar aapke paas apna adrenaline injector hai, to use turant lagayein. Uske theek baad 112 par call karein, ya lagate samay kisi aur se call karne ko kahein.",
                "112 ko batayein ki yeh serious allergy ho sakti hai.",
                "Let jayein. Agar saans lene mein mushkil ho, to baith jayein.",
                "Agar 5 minute baad bhi aap behtar na hon aur aapke paas doosra injector ho, to use lagayein.",
            ),
            question="Kya aapko saans lene mein mushkil hai, ya jeebh ya gala sooj raha hai?",
        ),
    },
    "head_injury": {
        "english": Reply(
            text="Ask someone near you to watch you closely. Some signs need 112 now.",
            steps=(
                "Call 112 if you are drowsy, confused, vomit again and again, have a fit, see double, cannot speak or walk well, or fluid or blood comes from your ear or nose. Ask someone near you to help and call 112 if you do not wake up or respond.",
                "Do not move if your neck or back may be hurt, unless there is danger.",
                "Do not take off your helmet.",
                "Ask someone near you to stay with you and keep checking that you are awake and breathing.",
            ),
            question="Are you fully awake and talking normally?",
        ),
        "hindi": Reply(
            text="अपने पास किसी से कहें कि आप पर पूरा ध्यान रखें। कुछ लक्षणों में तुरंत 112 की ज़रूरत होती है।",
            steps=(
                "112 पर कॉल करें अगर आपको नींद सी आ रही हो, आप उलझन में हों, बार-बार उल्टी करें, दौरा पड़े, एक चीज़ दो दिखें, ठीक से बोल या चल न पाएं, या कान या नाक से पानी जैसा कुछ या खून निकले। अपने पास किसी से मदद मांगें, और कहें कि अगर आप न जागें या जवाब न दें, तो वे 112 पर कॉल करें।",
                "अगर गर्दन या पीठ में चोट हो सकती है, तो न हिलें। सिर्फ़ खतरा होने पर ही हटें।",
                "अपना हेलमेट न उतारें।",
                "अपने पास किसी से कहें कि आपके साथ रहें और बार-बार देखते रहें कि आप होश में हैं और सांस ले रहे हैं।",
            ),
            question="क्या आप पूरी तरह होश में हैं और ठीक से बात कर पा रहे हैं?",
        ),
        "hinglish": Reply(
            text="Apne paas kisi se kahein ki aap par poora dhyaan rakhein. Kuch lakshanon mein turant 112 ki zaroorat hoti hai.",
            steps=(
                "112 par call karein agar aapko neend si aa rahi ho, aap uljhan mein hon, baar-baar ulti karein, daura pade, ek cheez do dikhein, theek se bol ya chal na payein, ya kaan ya naak se paani jaisa kuch ya khoon nikle. Apne paas kisi se madad maangein, aur kahein ki agar aap na jaagein ya jawab na dein, to ve 112 par call karein.",
                "Agar gardan ya peeth mein chot ho sakti hai, to na hilein. Sirf khatra hone par hi hatein.",
                "Apna helmet na utaarein.",
                "Apne paas kisi se kahein ki aapke saath rahein aur baar-baar dekhte rahein ki aap hosh mein hain aur saans le rahe hain.",
            ),
            question="Kya aap poori tarah hosh mein hain aur theek se baat kar pa rahe hain?",
        ),
    },
    "low_sugar": {
        "english": Reply(
            text="If you are fully awake, have sugar now.",
            steps=(
                "Only if you are fully awake and can swallow: have fruit juice, a sweet drink that is not diet or sugar-free, or 3 teaspoons of sugar.",
                "If you are drowsy, take nothing by mouth and call 112. Ask someone near you to help and call 112 if you do not respond.",
                "Call 112 if you are not better within 15 minutes.",
                "Ask someone near you to stay with you.",
            ),
            question="Are you fully awake and able to swallow?",
        ),
        "hindi": Reply(
            text="अगर आप पूरी तरह होश में हैं, तो अभी चीनी लें।",
            steps=(
                "सिर्फ़ तभी, जब आप पूरी तरह होश में हों और निगल सकें: फलों का रस, ऐसा मीठा ड्रिंक जो डाइट या शुगर-फ़्री न हो, या 3 छोटे चम्मच चीनी लें।",
                "अगर आप सुस्त हों या आपको नींद सी आ रही हो, तो मुंह से कुछ न लें और 112 पर कॉल करें। अपने पास किसी से मदद मांगें, और कहें कि अगर आप जवाब न दें, तो वे 112 पर कॉल करें।",
                "अगर 15 मिनट के अंदर आप बेहतर न हों, तो 112 पर कॉल करें।",
                "अपने पास किसी से साथ रहने को कहें।",
            ),
            question="क्या आप पूरी तरह होश में हैं और निगल सकते हैं?",
        ),
        "hinglish": Reply(
            text="Agar aap poori tarah hosh mein hain, to abhi cheeni lein.",
            steps=(
                "Sirf tabhi, jab aap poori tarah hosh mein hon aur nigal sakein: phalon ka juice, aisa meetha drink jo diet ya sugar-free na ho, ya 3 chhote chammach cheeni lein.",
                "Agar aap sust hon ya aapko neend si aa rahi ho, to munh se kuch na lein aur 112 par call karein. Apne paas kisi se madad maangein, aur kahein ki agar aap jawab na dein, to ve 112 par call karein.",
                "Agar 15 minute ke andar aap behtar na hon, to 112 par call karein.",
                "Apne paas kisi se saath rehne ko kahein.",
            ),
            question="Kya aap poori tarah hosh mein hain aur nigal sakte hain?",
        ),
    },
    "chemical_burn": {
        "english": Reply(
            text="Call 112 now. Rinse the chemical off with lots of water.",
            steps=(
                "Call 112, or ask someone to call while you start rinsing.",
                "Protect your hands with gloves if you can. Carefully take off clothes with the chemical on.",
                "If the chemical is dry, brush it off first.",
                "Keep your skin under cool or lukewarm running water for about 1 hour, or until help takes over.",
                "Do not put cream or any other chemical on the burn.",
            ),
            question="Is any of the chemical in your eyes?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। केमिकल को खूब सारे पानी से धोएं।",
            steps=(
                "112 पर कॉल करें, या किसी से कॉल करने को कहें और आप धोना शुरू करें।",
                "हो सके तो दस्ताने पहनकर अपने हाथ बचाएं। केमिकल लगे कपड़े सावधानी से उतारें।",
                "अगर केमिकल सूखा है, तो पहले उसे झाड़ दें।",
                "त्वचा को ठंडे या गुनगुने बहते पानी के नीचे करीब 1 घंटे तक रखें, या तब तक जब तक मदद करने वाले न संभाल लें।",
                "जली हुई जगह पर क्रीम या कोई और केमिकल न लगाएं।",
            ),
            question="क्या केमिकल आपकी आंखों में भी गया है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Chemical ko khoob saare paani se dhoyein.",
            steps=(
                "112 par call karein, ya kisi se call karne ko kahein aur aap dhona shuru karein.",
                "Ho sake to gloves pehenkar apne haath bachayein. Chemical lage kapde dhyan se utaarein.",
                "Agar chemical sookha hai, to pehle use jhaad dein.",
                "Skin ko thande ya gungune behte paani ke neeche kareeb 1 ghante tak rakhein, ya tab tak jab tak madad karne wale na sambhal lein.",
                "Jali hui jagah par cream ya koi aur chemical na lagayein.",
            ),
            question="Kya chemical aapki aankhon mein bhi gaya hai?",
        ),
    },
    "chemical_eye": {
        "english": Reply(
            text="Rinse your eye with clean water now.",
            steps=(
                "Hold your eye open and run lots of clean water over it for at least 20 minutes. The water must not be hot and the flow must be gentle.",
                "Call 112 or go to a hospital now if it is a strong chemical, such as acid, bleach or a strong cleaner. If you are not sure, call.",
                "Keep rinsing while you wait for help.",
                "Do not rub your eye.",
                "Take the bottle or packet with you.",
            ),
            question="What went into your eye?",
        ),
        "hindi": Reply(
            text="अपनी आंख को अभी साफ़ पानी से धोएं।",
            steps=(
                "आंख को खुला रखें और उस पर कम से कम 20 मिनट तक खूब सारा साफ़ पानी डालते रहें। पानी गरम न हो और धार हल्की हो।",
                "अगर केमिकल तेज़ है, जैसे तेज़ाब, ब्लीच या कोई तेज़ क्लीनर, तो अभी 112 पर कॉल करें या अस्पताल जाएं। अगर पक्का पता न हो, तो कॉल करें।",
                "मदद आने तक आंख धोते रहें।",
                "आंख को न रगड़ें।",
                "बोतल या पैकेट साथ ले जाएं।",
            ),
            question="आपकी आंख में क्या गया है?",
        ),
        "hinglish": Reply(
            text="Apni aankh ko abhi saaf paani se dhoyein.",
            steps=(
                "Aankh ko khula rakhein aur us par kam se kam 20 minute tak khoob saara saaf paani daalte rahein. Paani garam na ho aur dhaar halki ho.",
                "Agar chemical tez hai, jaise acid, bleach ya koi tez cleaner, to abhi 112 par call karein ya aspatal jayein. Agar pakka pata na ho, to call karein.",
                "Madad aane tak aankh dhote rahein.",
                "Aankh ko na ragdein.",
                "Bottle ya packet saath le jayein.",
            ),
            question="Aapki aankh mein kya gaya hai?",
        ),
    },
    "heatstroke": {
        "english": Reply(
            text="Call 112 now. Cool down while you wait.",
            steps=(
                "Call 112 if you are confused, faint, have a fit, breathe fast, have hot skin that is not sweating, or are not better after 30 minutes of cooling.",
                "Move to a cool place and take off extra clothes.",
                "Wet your skin with cool water and use a fan.",
                "Drink water only if you are fully awake and can swallow.",
                "Ask someone near you to help. If you stop responding, they should tell 112, check your breathing and follow their CPR instructions.",
            ),
            question="Are you fully awake and able to talk normally?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। मदद आने तक खुद को ठंडा करें।",
            steps=(
                "112 पर कॉल करें अगर आप उलझन में हों, बेहोशी आए, दौरा पड़े, सांस तेज़ चले, त्वचा गरम हो पर पसीना न आए, या 30 मिनट ठंडा करने के बाद भी आराम न हो।",
                "किसी ठंडी जगह जाएं और फ़ालतू कपड़े उतार दें।",
                "अपनी त्वचा को ठंडे पानी से गीला करें और पंखा चलाएं।",
                "पानी तभी पिएं, जब आप पूरी तरह होश में हों और निगल सकते हों।",
                "अपने पास किसी से मदद मांगें। अगर आप जवाब देना बंद कर दें, तो वे 112 को बताएं, आपकी सांस की जाँच करें और उनके सीपीआर के निर्देश मानें।",
            ),
            question="क्या आप पूरी तरह होश में हैं और ठीक से बात कर पा रहे हैं?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Madad aane tak khud ko thanda karein.",
            steps=(
                "112 par call karein agar aap uljhan mein hon, behoshi aaye, daura pade, saans tez chale, skin garam ho par paseena na aaye, ya 30 minute thanda karne ke baad bhi aaram na ho.",
                "Kisi thandi jagah jayein aur faaltu kapde utaar dein.",
                "Apni skin ko thande paani se geela karein aur pankha chalayein.",
                "Paani tabhi piyein, jab aap poori tarah hosh mein hon aur nigal sakte hon.",
                "Apne paas kisi se madad maangein. Agar aap jawab dena band kar dein, to ve 112 ko batayein, aapki saans ki jaanch karein aur CPR ke liye jaisa 112 kahe, vaisa karein.",
            ),
            question="Kya aap poori tarah hosh mein hain aur theek se baat kar pa rahe hain?",
        ),
    },
    "nosebleed": {
        "english": Reply(
            text="Sit down, lean forward and pinch your nose.",
            steps=(
                "Sit down and lean forward, with your mouth open.",
                "Pinch your nose just above the nostrils for 10 to 15 minutes. Breathe through your mouth.",
                "Go to a hospital now if it lasts longer than 15 minutes, the bleeding is heavy, or you feel weak or dizzy.",
                "Call 112 if it started after a hit on the head, or breathing is difficult.",
            ),
            question="Did it start after a hit or a fall?",
        ),
        "hindi": Reply(
            text="बैठ जाएं, आगे झुकें और अपनी नाक दबाएं।",
            steps=(
                "बैठ जाएं और मुंह खुला रखकर आगे झुकें।",
                "नाक को नथुनों के ठीक ऊपर से 10 से 15 मिनट तक दबाकर रखें। मुंह से सांस लें।",
                "अगर खून 15 मिनट से ज़्यादा बहे, बहुत ज़्यादा बहे, या आपको कमज़ोरी या चक्कर आए, तो अभी अस्पताल जाएं।",
                "अगर यह सिर पर चोट लगने के बाद शुरू हुआ हो, या सांस लेने में दिक्कत हो, तो 112 पर कॉल करें।",
            ),
            question="क्या यह चोट लगने या गिरने के बाद शुरू हुआ?",
        ),
        "hinglish": Reply(
            text="Baith jayein, aage jhukein aur apni naak dabayein.",
            steps=(
                "Baith jayein aur munh khula rakhkar aage jhukein.",
                "Naak ko nathunon ke theek upar se 10 se 15 minute tak dabakar rakhein. Munh se saans lein.",
                "Agar khoon 15 minute se zyada bahe, bahut zyada bahe, ya aapko kamzori ya chakkar aaye, to abhi aspatal jayein.",
                "Agar yeh sir par chot lagne ke baad shuru hua ho, ya saans lene mein dikkat ho, to 112 par call karein.",
            ),
            question="Kya yeh chot lagne ya girne ke baad shuru hua?",
        ),
    },
    "asthma_attack": {
        "english": Reply(
            text="Sit up and use your blue inhaler now.",
            steps=(
                "Sit up straight and try to stay calm.",
                "Take 1 puff of your own blue reliever inhaler every 30 to 60 seconds, up to 10 puffs. If you have your own asthma plan or a combined inhaler (AIR or MART), follow that plan.",
                "Call 112 if you have no inhaler, it gets worse at any time, or you are not better after 10 puffs.",
                "If there is no ambulance after 10 minutes and you are not better, repeat step 2.",
                "Ask someone near you to help. If you stop responding, they should tell 112 and follow their CPR instructions.",
            ),
            question="Do you have your inhaler with you?",
        ),
        "hindi": Reply(
            text="सीधे बैठें और अभी अपना नीला इनहेलर लें।",
            steps=(
                "सीधे बैठें और शांत रहने की कोशिश करें।",
                "अपने नीले रिलीवर इनहेलर का 1 पफ़ हर 30 से 60 सेकंड में लें, ज़्यादा से ज़्यादा 10 पफ़। अगर आपके पास अपना अस्थमा प्लान या मिला-जुला इनहेलर (AIR या MART) है, तो उस प्लान के हिसाब से चलें।",
                "अगर आपके पास इनहेलर न हो, हालत कभी भी बिगड़े, या 10 पफ़ के बाद भी आराम न हो, तो 112 पर कॉल करें।",
                "अगर 10 मिनट बाद भी एम्बुलेंस न आए और आराम न हो, तो कदम 2 दोहराएं।",
                "अपने पास किसी से मदद मांगें। अगर आप जवाब देना बंद कर दें, तो वे 112 को बताएं और उनके सीपीआर के निर्देश मानें।",
            ),
            question="क्या आपका इनहेलर आपके पास है?",
        ),
        "hinglish": Reply(
            text="Seedhe baithein aur abhi apna neela inhaler lein.",
            steps=(
                "Seedhe baithein aur shaant rehne ki koshish karein.",
                "Apne neele reliever inhaler ka 1 puff har 30 se 60 second mein lein, zyada se zyada 10 puff. Agar aapke paas apna asthma plan ya combined inhaler (AIR ya MART) hai, to us plan ke hisaab se chalein.",
                "Agar aapke paas inhaler na ho, haalat kabhi bhi bigde, ya 10 puff ke baad bhi aaram na ho, to 112 par call karein.",
                "Agar 10 minute baad bhi ambulance na aaye aur aaram na ho, to step 2 dohrayein.",
                "Apne paas kisi se madad maangein. Agar aap jawab dena band kar dein, to ve 112 ko batayein aur CPR ke liye jaisa 112 kahe, vaisa karein.",
            ),
            question="Kya aapka inhaler aapke paas hai?",
        ),
    },
    "severed_part": {
        "english": Reply(
            text="Call 112 now. Stop the bleeding first.",
            steps=(
                "Call 112 now.",
                "Press firmly on your wound with a clean cloth and keep pressing.",
                "Ask someone near you to wrap the cut-off part in a clean, damp cloth and put it in a sealed plastic bag.",
                "Put that bag in ice water or in another bag with ice. The part must not touch the ice directly.",
                "Take the part to the hospital with you.",
            ),
            question="Is the bleeding slowing down?",
        ),
        "hindi": Reply(
            text="अभी 112 पर कॉल करें। पहले खून रोकें।",
            steps=(
                "अभी 112 पर कॉल करें।",
                "अपने घाव को साफ़ कपड़े से ज़ोर से दबाएं और दबाए रखें।",
                "अपने पास किसी से कहें कि कटे हुए हिस्से को साफ़, गीले कपड़े में लपेटे और बंद प्लास्टिक की थैली में रखे।",
                "उस थैली को बर्फ़ वाले पानी में या बर्फ़ से भरी दूसरी थैली में रखें। कटा हुआ हिस्सा सीधे बर्फ़ को न छुए।",
                "कटा हुआ हिस्सा अपने साथ अस्पताल ले जाएं।",
            ),
            question="क्या खून बहना कम हो रहा है?",
        ),
        "hinglish": Reply(
            text="Abhi 112 par call karein. Pehle khoon rokein.",
            steps=(
                "Abhi 112 par call karein.",
                "Apne ghaav ko saaf kapde se zor se dabayein aur dabaye rakhein.",
                "Apne paas kisi se kahein ki kate hue hisse ko saaf, geele kapde mein lapete aur band plastic ki thaili mein rakhe.",
                "Us thaili ko barf wale paani mein ya barf se bhari doosri thaili mein rakhein. Kata hua hissa seedhe barf ko na chhuye.",
                "Kata hua hissa apne saath aspatal le jayein.",
            ),
            question="Kya khoon behna kam ho raha hai?",
        ),
    },
    "swallowed_object": {
        "english": Reply(
            text="Go to a hospital now if it could be a battery or a magnet.",
            steps=(
                "If you cannot breathe, cough or speak, call 112 and get someone near you to help.",
                "For a battery, a magnet, or if you do not know what it was, go to the emergency department now, or call 112. Do not wait for signs.",
                "Do not make yourself vomit.",
                "Do not eat or drink anything.",
                "Tell the doctors what it was and when. Take the packet with you.",
            ),
            question="Could it be a battery or a magnet?",
        ),
        "hindi": Reply(
            text="अगर वह बैटरी या चुंबक हो सकता है, तो अभी अस्पताल जाएं।",
            steps=(
                "अगर आप सांस नहीं ले पा रहे, खांस नहीं पा रहे या बोल नहीं पा रहे, तो 112 पर कॉल करें और अपने पास किसी से मदद मांगें।",
                "अगर बैटरी या चुंबक निगला है, या पता नहीं कि क्या निगला है, तो अभी अस्पताल की इमरजेंसी में जाएं या 112 पर कॉल करें। तकलीफ़ दिखने का इंतज़ार न करें।",
                "खुद से उल्टी न करें।",
                "कुछ न खाएं और न पिएं।",
                "डॉक्टरों को बताएं कि क्या निगला और कब। पैकेट साथ ले जाएं।",
            ),
            question="क्या वह बैटरी या चुंबक हो सकता है?",
        ),
        "hinglish": Reply(
            text="Agar woh battery ya chumbak (magnet) ho sakta hai, to abhi aspatal jayein.",
            steps=(
                "Agar aap saans nahin le pa rahe, khaans nahin pa rahe ya bol nahin pa rahe, to 112 par call karein aur apne paas kisi se madad maangein.",
                "Agar battery ya magnet nigla hai, ya pata nahin ki kya nigla hai, to abhi aspatal ki emergency mein jayein ya 112 par call karein. Takleef dikhne ka intezaar na karein.",
                "Khud se ulti na karein.",
                "Kuch na khayein aur na piyein.",
                "Doctoron ko batayein ki kya nigla aur kab. Packet saath le jayein.",
            ),
            question="Kya woh battery ya magnet ho sakta hai?",
        ),
    },
}
# Asked when a child is choking and the age is unknown, because babies need another guide.
UNDER_ONE_QUESTION: dict[Language, str] = {
    "english": "Is the child under 1 year old?",
    "hindi": "क्या बच्चा 1 साल से छोटा है?",
    "hinglish": "Kya bachcha 1 saal se chhota hai?",
}

# --- general information, shown after the emergency steps. Word for word from docs/GUIDE_SOURCES.md, section 3.
RightsKey = Literal[
    "good_samaritan", "hospital_payment", "dv_rights", "zero_fir", "fir_refused", "child_abuse", "fraud_now", "fraud_2027"
]
RIGHTS_LABEL: dict[Language, str] = {
    "english": "Know your rights (general information, not legal advice): ",
    "hindi": "अपने अधिकार जानें (सामान्य जानकारी, कानूनी सलाह नहीं): ",
    "hinglish": "Apne adhikar jaanein (saamanya jaankari, kanooni salah nahin): ",
}
RIGHTS: dict[RightsKey, dict[Language, str]] = {
    "good_samaritan": {
        "english": "If you help a road accident victim in good faith, the law protects you. You cannot be forced to give your name.",
        "hindi": "अगर आप नेक नीयत से सड़क दुर्घटना के पीड़ित की मदद करते हैं, तो कानून आपकी रक्षा करता है। आपको अपना नाम बताने के लिए मजबूर नहीं किया जा सकता।",
        "hinglish": "Agar aap nek neeyat se sadak durghatna ke peedit ki madad karte hain, to kanoon aapki raksha karta hai. Aapko apna naam batane ke liye majboor nahin kiya ja sakta.",
    },
    "hospital_payment": {
        "english": "A hospital cannot ask the person who helped for payment for emergency care.",
        "hindi": "अस्पताल मदद करने वाले व्यक्ति से इमरजेंसी इलाज के पैसे नहीं मांग सकता।",
        "hinglish": "Aspatal madad karne wale vyakti se emergency ilaaj ke paise nahin maang sakta.",
    },
    "dv_rights": {
        "english": "A woman facing violence at home can ask a Magistrate for a protection order and can stay in the shared home. Free legal help: 15100.",
        "hindi": "घर में हिंसा झेल रही महिला मजिस्ट्रेट से सुरक्षा आदेश मांग सकती है और साझे घर में रह सकती है। मुफ़्त कानूनी मदद: 15100।",
        "hinglish": "Ghar mein hinsa jhel rahi mahila Magistrate se suraksha aadesh (protection order) maang sakti hai aur saajhe ghar mein reh sakti hai. Muft kanooni madad: 15100.",
    },
    "zero_fir": {
        "english": "You can report a crime at any police station, even if it happened somewhere else. You can ask for a free copy of the FIR.",
        "hindi": "आप किसी भी पुलिस थाने में अपराध की रिपोर्ट कर सकते हैं, चाहे वह कहीं और हुआ हो। आप एफ़आईआर की मुफ़्त कॉपी मांग सकते हैं।",
        "hinglish": "Aap kisi bhi police thane mein apradh ki report kar sakte hain, chahe vah kahin aur hua ho. Aap FIR ki muft copy maang sakte hain.",
    },
    "fir_refused": {
        "english": "If the police refuse, you can write to the Superintendent of Police or apply to a Magistrate.",
        "hindi": "अगर पुलिस मना करे, तो आप पुलिस अधीक्षक (एसपी) को लिख सकते हैं या मजिस्ट्रेट के पास आवेदन कर सकते हैं।",
        "hinglish": "Agar police mana kare, to aap Superintendent of Police (SP) ko likh sakte hain ya Magistrate ke paas aavedan kar sakte hain.",
    },
    "child_abuse": {
        "english": "Sexual abuse of a child must be reported to the police. A person who reports in good faith is protected.",
        "hindi": "बच्चे के यौन शोषण की रिपोर्ट पुलिस को करना ज़रूरी है। नेक नीयत से रिपोर्ट करने वाले व्यक्ति को सुरक्षा मिलती है।",
        "hinglish": "Bachche ke yaun shoshan ki report police ko karna zaroori hai. Nek neeyat se report karne wale vyakti ko suraksha milti hai.",
    },
    "fraud_now": {
        "english": "Report to your bank and to 1930 or cybercrime.gov.in as early as you can.",
        "hindi": "जितनी जल्दी हो सके अपने बैंक को और 1930 या cybercrime.gov.in पर शिकायत करें।",
        "hinglish": "Jitni jaldi ho sake apne bank ko aur 1930 ya cybercrime.gov.in par shikayat karein.",
    },
    "fraud_2027": {
        "english": "Only for fraud on or after 1 January 2027: tell the bank AND 1930 or the portal within 5 days. Some protection and compensation depends on it.",
        "hindi": "सिर्फ़ 1 जनवरी 2027 को या उसके बाद हुए फ्रॉड के लिए: बैंक को और साथ ही 1930 या पोर्टल पर, दोनों जगह, 5 दिनों के अंदर बताएं। कुछ सुरक्षा और मुआवज़ा इस पर निर्भर करता है।",
        "hinglish": "Sirf 1 January 2027 ko ya uske baad hue fraud ke liye: bank ko aur saath hi 1930 ya portal par, dono jagah, 5 dinon ke andar batayein. Kuch suraksha aur muaavza is par nirbhar karta hai.",
    },
}

# Added after the 112 step when there is bleeding and the reply has no bleeding step of its own.
BLEEDING_STEP: dict[Language, str] = {
    language: reply.steps[2] for language, reply in REPLIES["road_accident"].items()
}
# Used instead of BLEEDING_STEP when something is stuck in the wound.
# Based on https://www.nhs.uk/conditions/cuts-and-grazes/.
STUCK_STEP: dict[Language, str] = {
    "english": "If something is stuck in the wound, do not pull it out. Press firmly on either side of it, not on it.",
    "hindi": "अगर घाव में कुछ फंसा है, तो उसे बाहर न निकालें। उसके ऊपर नहीं, बल्कि उसके दोनों तरफ़ ज़ोर से दबाएं।",
    "hinglish": "Agar ghaav mein kuch phansa hai, to use bahar na nikalein. Uske upar nahin, balki uske dono taraf zor se dabayein.",
}
# The last step of the "unknown" reply, because the rules miss many signs of self-harm. It is left out
# when a danger such as a fire was found.
LOW_MOOD_STEP: dict[Language, str] = {
    "english": "If you are feeling very low or having thoughts of hurting yourself, call Tele-MANAS on 14416.",
    "hindi": "अगर आपका मन बहुत परेशान है या खुद को चोट पहुँचाने के ख्याल आ रहे हैं, तो टेली-मानस को 14416 पर कॉल करें।",
    "hinglish": "Agar aapka mann bahut pareshan hai ya khud ko chot pahunchane ke khayal aa rahe hain, to Tele-MANAS ko 14416 par call karein.",
}
# The position of the "press firmly" step that STUCK_STEP replaces.
PRESS_STEP: dict[ReplyKey, int] = {"road_accident": 2, "violence": 2}
ROAD_SELF_STEP: dict[Language, str] = {
    "english": "If you are hurt, do not move unless there is danger, such as fire or traffic.",
    "hindi": "अगर आपको चोट लगी है, तो अपनी जगह से न हिलें। सिर्फ़ तभी हटें जब वहाँ खतरा हो, जैसे आग या ट्रैफ़िक।",
    "hinglish": "Agar aapko chot lagi hai, to apni jagah se na hilein. Sirf tabhi hatein jab wahan khatra ho, jaise aag ya traffic.",
}
# Asked after the first question of a reply was answered.
STUCK_QUESTION: dict[Language, str] = {
    "english": "Is something stuck inside?",
    "hindi": "क्या अंदर कुछ फंसा है?",
    "hinglish": "Kya andar kuch phansa hai?",
}
ON_PHONE_QUESTION: dict[Language, str] = {
    language: str(reply.question) for language, reply in REPLIES["medical_unclear"].items()
}
REPLIES_WITH_BLEEDING_STEP: set[ReplyKey] = {"road_accident", "violence", "minor_cut", "severed_part"}

CALL_NOW: dict[
    Literal[
        "default",
        "cyber_fraud",
        "domestic_violence",
        "minor_cut",
        "road_damage",
        "emotional_support",
        "emotional_support_other",
        "sharing",
    ],
    dict[Language, str],
] = {
    # These reuse the 112 step of the reply, because there may be no emergency.
    "road_damage": {language: r.steps[-1] for language, r in REPLIES["road_damage"].items()},
    "emotional_support": {
        language: r.steps[-1] for language, r in REPLIES["emotional_support"].items()
    },
    "emotional_support_other": {
        language: r.steps[-1] for language, r in REPLIES["emotional_support_other"].items()
    },
    "sharing": {language: r.steps[-1] for language, r in REPLIES["sharing"].items()},
    "minor_cut": {
        "english": "Call 112 if the bleeding does not stop, blood spurts out, or something is stuck inside.",
        "hindi": "अगर खून बहना बंद न हो, खून की तेज़ धार निकले या अंदर कुछ फंसा हो, तो 112 पर कॉल करें।",
        "hinglish": "Agar khoon behna band na ho, khoon ki tez dhaar nikle ya andar kuch phansa ho, to 112 par call karein.",
    },
    "default": {
        "english": "Call 112 now and tell them your location.",
        "hindi": "अभी 112 पर कॉल करें और बताएं कि आप कहाँ हैं।",
        "hinglish": "Abhi 112 par call karein aur batayein ki aap kahan hain.",
    },
    "cyber_fraud": {
        "english": "Call 1930 now to report the fraud. If anyone is in danger, call 112.",
        "hindi": "फ्रॉड की शिकायत करने के लिए अभी 1930 पर कॉल करें। अगर कोई खतरे में है, तो 112 पर कॉल करें।",
        "hinglish": "Fraud ki shikayat karne ke liye abhi 1930 par call karein. Agar koi khatre mein hai, to 112 par call karein.",
    },
    "domestic_violence": {
        "english": "If you are in danger, call 112 as soon as it is safe to call.",
        "hindi": "अगर आप खतरे में हैं, तो जैसे ही कॉल करना सुरक्षित हो, 112 पर कॉल करें।",
        "hinglish": "Agar aap khatre mein hain, to jaise hi call karna surakshit ho, 112 par call karein.",
    },
}

# Every guide carries this label.
LABEL: dict[Language, str] = {
    "english": "Written from published sources. Not reviewed by a doctor or lawyer.",
    "hindi": "प्रकाशित स्रोतों से लिखा गया। किसी डॉक्टर या वकील ने इसकी समीक्षा नहीं की है।",
    "hinglish": "Prakashit sources se likha gaya. Kisi doctor ya vakeel ne iski sameeksha nahin ki hai.",
}
_NOT_CALLED: dict[Language, str] = {
    "english": "This app has not called the police or an ambulance. Test version.",
    "hindi": "इस ऐप ने पुलिस या एम्बुलेंस को कॉल नहीं किया है। टेस्ट वर्ज़न।",
    "hinglish": "Is app ne police ya ambulance ko call nahin kiya hai. Test version.",
}
# The choice "Thoughts of hurting myself" on the page, before the person has written anything. Every sentence comes from a page in
# sources.HURT_MYSELF_SOURCES. No method is ever named. After the first message, the reply "self_harm" above is used.
HURT_MYSELF: dict[Language, Reply] = {
    "english": Reply(
        text="You do not have to struggle with this alone. Help is there right now.",
        steps=(
            "If you feel you may hurt yourself right now, call 112.",
            "Call Tele-MANAS on 14416. You can talk to someone there about how you feel.",
            "Tell someone you trust how you feel.",
            "Go to a safe place, such as the home of a friend.",
        ),
        question=None,
    ),
    "hindi": Reply(
        text="आपको यह सब अकेले नहीं झेलना है। मदद अभी मौजूद है।",
        steps=(
            "अगर लगता है कि आप अभी खुद को चोट पहुंचा सकते हैं, तो 112 पर कॉल करें।",
            "टेली-मानस को 14416 पर कॉल करें। वहां आप किसी से अपने मन की बात कर सकते हैं।",
            "जिस पर आपको भरोसा हो, उसे बताएं कि आप कैसा महसूस कर रहे हैं।",
            "किसी सुरक्षित जगह जाएं, जैसे किसी दोस्त के घर।",
        ),
        question=None,
    ),
    "hinglish": Reply(
        text="Aapko yeh sab akele nahin jhelna hai. Madad abhi maujood hai.",
        steps=(
            "Agar lagta hai ki aap abhi khud ko chot pahuncha sakte hain, to 112 par call karein.",
            "Tele-MANAS ko 14416 par call karein. Wahan aap kisi se apne mann ki baat kar sakte hain.",
            "Jis par aapko bharosa ho, use batayein ki aap kaisa mehsoos kar rahe hain.",
            "Kisi surakshit jagah jayein, jaise kisi dost ke ghar.",
        ),
        question=None,
    ),
}

NOTICE: dict[Language, str] = {language: f"{text} {LABEL[language]}" for language, text in _NOT_CALLED.items()}
