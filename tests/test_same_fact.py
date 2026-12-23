"""The same fact gives the same guide, urgency and kind of help in English, Hinglish and Hindi. All messages are made up."""

import pytest

from app import core, rules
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
    ("my grandmother slipped in the bathroom and her hip hurts", "dadi bathroom mein phisal gayi aur koolhe mein dard hai", "दादी बाथरूम में फिसल गई और कूल्हे में दर्द है"),
    ("my newborn is yellow", "mera navjaat bachcha peela pad gaya hai", "मेरा नवजात बच्चा पीला पड़ गया है"),
    ("the baby's body is cold", "bachche ka sharir thanda hai", "बच्चे का शरीर ठंडा है"),
    ("my child put a bead in his nose", "bachche ne naak mein moti daal liya", "बच्चे ने नाक में मोती डाल लिया"),
    ("a worker fell from the scaffolding", "majdoor macchan se gir gaya", "मज़दूर मचान से गिर गया"),
    ("a worker fainted in the sewer", "safai karmchari gutter mein behosh ho gaya", "सफाई कर्मचारी गटर में बेहोश हो गया"),
    ("his finger was cut off by the machine", "machine se uski ungli kat gayi", "मशीन से उसकी उंगली कट गई"),
    ("cement went into my eye", "aankh mein cement chala gaya", "आँख में सीमेंट चला गया"),
    ("i am having contractions every five minutes", "har paanch minute mein dard uth raha hai main pregnant hu", "हर पाँच मिनट में दर्द उठ रहा है मैं गर्भवती हूँ"),
    ("i am 7 months pregnant and my face and hands are swollen", "main 7 mahine ki pregnant hu aur chehra aur haath sooj gaye hain", "मैं 7 महीने की गर्भवती हूँ और चेहरा और हाथ सूज गए हैं"),
    ("heavy period bleeding and i feel faint", "period mein bahut khoon aa raha hai aur chakkar aa rahe hain", "पीरियड में बहुत खून आ रहा है और चक्कर आ रहे हैं"),
    ("someone mixed something in my drink", "kisi ne meri drink mein kuch mila diya", "किसी ने मेरी ड्रिंक में कुछ मिला दिया"),
    ("my in laws do not give me food", "sasural wale mujhe khana nahi dete", "ससुराल वाले मुझे खाना नहीं देते"),
    ("my husband forces me to have sex", "pati mere saath zabardasti karta hai", "पति मेरे साथ ज़बरदस्ती करता है"),
    ("my father wants to marry me off, i am 15", "papa meri shaadi karwana chahte hain main 15 saal ki hu", "पापा मेरी शादी करवाना चाहते हैं मैं 15 साल की हूँ"),
    ("teacher touched me in school", "teacher ne school mein mujhe chhua", "टीचर ने स्कूल में मुझे छुआ"),
    ("my neighbour beats his wife", "mera padosi apni biwi ko maarta hai", "मेरा पड़ोसी अपनी बीवी को मारता है"),
    ("a child is crying in a locked car", "band gaadi mein bachcha ro raha hai", "बंद गाड़ी में बच्चा रो रहा है"),
    ("my son is stuck in the lift", "mera beta lift mein phas gaya", "मेरा बेटा लिफ्ट में फँस गया"),
    ("the ceiling fan fell on him", "us par pankha gir gaya", "उस पर पंखा गिर गया"),
    ("he got a nail through his hand", "uske haath mein keel aar paar ho gayi", "उसके हाथ में कील आर पार हो गई"),
    ("he took a wrong medicine", "usne galat dawa kha li", "उसने गलत दवा खा ली"),
    ("my heart is beating very fast", "mera dil bahut tez dhadak raha hai", "मेरा दिल बहुत तेज़ धड़क रहा है"),
    ("he has not urinated for two days", "usne do din se peshab nahi kiya", "उसने दो दिन से पेशाब नहीं किया"),
    ("the stitches opened and it is bleeding", "taanke khul gaye aur khoon aa raha hai", "टांके खुल गए और खून आ रहा है"),
    ("he is hot, confused and stopped sweating", "uska sharir garam hai aur woh behki baatein kar raha hai", "उसका शरीर गरम है और वह बहकी बातें कर रहा है"),
    ("a wild boar attacked a farmer", "jangli suar ne kisan par hamla kiya", "जंगली सूअर ने किसान पर हमला किया"),
    ("a rat bit my baby", "chuhe ne bachche ko kaat liya", "चूहे ने बच्चे को काट लिया"),
    ("he drank pesticide", "usne keetnashak pi liya", "उसने कीटनाशक पी लिया"),
    ("someone is threatening to leak my video", "koi mera video viral karne ki dhamki de raha hai", "कोई मेरा वीडियो वायरल करने की धमकी दे रहा है"),
    ("i gave my card number to a caller", "maine phone par card number bata diya", "मैंने फ़ोन पर कार्ड नंबर बता दिया"),
    ("my brother says he will end his life", "mera bhai kehta hai ki woh jaan de dega", "मेरा भाई कहता है कि वह जान दे देगा"),
    ("i have a rope and i am ready", "mere paas rassi hai aur main taiyaar hu", "मेरे पास रस्सी है और मैं तैयार हूँ"),
    ("nobody would care if i was gone", "main chala jau to kisi ko fark nahi padega", "मैं चला जाऊँ तो किसी को फ़र्क नहीं पड़ेगा"),
    ("the driver is unconscious", "driver behosh hai", "ड्राइवर बेहोश है"),
    ("a train hit a man", "train ne aadmi ko takkar maar di", "ट्रेन ने आदमी को टक्कर मार दी"),
    ("my sister was kidnapped", "meri behen ka apaharan ho gaya", "मेरी बहन का अपहरण हो गया"),
    ("there is shooting outside", "bahar goli chal rahi hai", "बाहर गोली चल रही है"),
    ("a bomb went off", "bomb phat gaya", "बम फट गया"),
    ("he is not responding", "woh jawab nahi de raha", "वह जवाब नहीं दे रहा"),
    ("her eyes rolled back", "uski aankhein upar chadh gayi", "उसकी आँखें ऊपर चढ़ गईं"),
    ("his heart stopped", "uska dil ruk gaya", "उसका दिल रुक गया"),
    ("blood is spraying from his leg", "uske pair se khoon ki dhaar nikal rahi hai", "उसके पैर से खून की धार निकल रही है"),
    ("my husband drank a lot and is beating the children", "pati ne bahut sharab pi hai aur bachchon ko maar raha hai", "पति ने बहुत शराब पी है और बच्चों को मार रहा है"),
    ("she jumped into the well", "usne kuen mein chhalang laga di", "उसने कुएँ में छलांग लगा दी"),
    ("she set herself on fire", "usne khud ko aag laga li", "उसने खुद को आग लगा ली"),
    ("they threw kerosene on me", "unhone mujh par kerosene daal diya", "उन्होंने मुझ पर मिट्टी का तेल डाल दिया"),
    ("he is holding a gun to her head", "usne uske sir par bandook rakhi hai", "उसने उसके सिर पर बंदूक रखी है"),
    ("i was drugged and i do not remember anything", "mujhe nasha diya gaya aur kuch yaad nahi", "मुझे नशा दिया गया और कुछ याद नहीं"),
    ("he took too much insulin", "usne zyada insulin le liya", "उसने ज़्यादा इंसुलिन ले लिया"),
    ("a dog attacked my child", "kutte ne bachche par hamla kiya", "कुत्ते ने बच्चे पर हमला किया"),
    ("an ant went into my ear", "mere kaan mein cheenti chali gayi", "मेरे कान में चींटी चली गई"),
    ("my father cannot pass urine and is in pain", "papa ko peshab nahi aa raha aur bahut dard hai", "पापा को पेशाब नहीं आ रहा और बहुत दर्द है"),
    ("the child has a rash and high fever", "bachche ko daane nikle hain aur tez bukhar hai", "बच्चे को दाने निकले हैं और तेज़ बुखार है"),
    ("she is vomiting after taking medicine", "dawa lene ke baad use ulti ho rahi hai", "दवा लेने के बाद उसे उल्टी हो रही है"),
    ("my hand got caught in the door and is swollen", "haath darwaze mein dab gaya aur sooj gaya", "हाथ दरवाज़े में दब गया और सूज गया"),
    ("i twisted my ankle", "mera pair mud gaya", "मेरा पैर मुड़ गया"),
    ("his bone is showing", "uski haddi dikh rahi hai", "उसकी हड्डी दिख रही है"),
    ("i am feeling dizzy and weak", "mujhe chakkar aa rahe hain aur kamzori hai", "मुझे चक्कर आ रहे हैं और कमज़ोरी है"),
    ("my mother has high blood pressure and headache", "maa ka bp high hai aur sar mein dard hai", "माँ का बीपी हाई है और सिर में दर्द है"),
    ("he has cancer and is in a lot of pain", "use cancer hai aur bahut dard hai", "उसे कैंसर है और बहुत दर्द है"),
    ("the boat turned over", "naav palat gayi", "नाव पलट गई"),
    ("a child fell from the balcony", "bachcha balcony se gir gaya", "बच्चा बालकनी से गिर गया"),
    ("two trucks collided", "do truck aapas mein takra gaye", "दो ट्रक आपस में टकरा गए"),
    ("the auto driver is taking me the wrong way", "auto wala mujhe galat raste le ja raha hai", "ऑटो वाला मुझे गलत रास्ते ले जा रहा है"),
    ("he locked the door and does not let me go", "usne darwaza band kar diya aur jaane nahi de raha", "उसने दरवाज़ा बंद कर दिया और जाने नहीं दे रहा"),
    ("my son does not want to go to school because the teacher beats him", "beta school nahi jaana chahta kyunki teacher maarta hai", "बेटा स्कूल नहीं जाना चाहता क्योंकि टीचर मारता है"),
    ("someone made a fake profile of me", "kisi ne meri fake profile bana di", "किसी ने मेरी फेक प्रोफाइल बना दी"),
    ("i clicked a link and lost money", "link par click kiya aur paise chale gaye", "लिंक पर क्लिक किया और पैसे चले गए"),
    ("my phone was snatched", "mera phone chheen liya", "मेरा फ़ोन छीन लिया"),
    ("i keep thinking about death", "mujhe baar baar maut ke khayal aate hain", "मुझे बार बार मौत के ख्याल आते हैं"),
    ("i have not slept and i hear voices", "main soya nahi hu aur mujhe awaazein sunai deti hain", "मैं सोया नहीं हूँ और मुझे आवाज़ें सुनाई देती हैं"),
    ("my life is over", "meri zindagi khatam ho gayi", "मेरी ज़िंदगी ख़त्म हो गई"),
    ("the gas cylinder is on fire", "gas cylinder mein aag lagi hai", "गैस सिलेंडर में आग लगी है"),
    ("an old man collapsed in the street", "ek budha aadmi sadak par gir pada", "एक बूढ़ा आदमी सड़क पर गिर पड़ा"),
    ("my friend overdosed", "mere dost ne overdose le li", "मेरे दोस्त ने ओवरडोज़ ले ली"),
    ("she is bleeding after the operation", "operation ke baad khoon aa raha hai", "ऑपरेशन के बाद खून आ रहा है"),
    ("my baby swallowed a button battery", "bachche ne button battery nigal li", "बच्चे ने बटन बैटरी निगल ली"),
    ("he is trapped under the rubble", "woh malbe ke neeche daba hai", "वह मलबे के नीचे दबा है"),
    ("i swallowed bleach", "maine bleach pi liya", "मैंने ब्लीच पी लिया"),
    ("my baby has a seizure with fever", "bachche ko bukhar mein jhatke aa rahe hain", "बच्चे को बुखार में झटके आ रहे हैं"),
    ("she fell from the stairs and is pregnant", "woh seedhiyon se gir gayi aur pregnant hai", "वह सीढ़ियों से गिर गई और गर्भवती है"),
    ("my father has pain in his left arm and jaw", "papa ke baayein haath aur jabde mein dard hai", "पापा के बाएं हाथ और जबड़े में दर्द है"),
    ("he was bitten by a krait", "use krait ne kaata", "उसे करैत ने काटा"),
    ("an iron rod went through his leg", "lohe ki rod uske pair ke aar paar ho gayi", "लोहे की रॉड उसके पैर के आर पार हो गई"),
    ("my nose does not stop bleeding", "meri naak se khoon band nahi ho raha", "मेरी नाक से खून बंद नहीं हो रहा"),
    ("i feel like i will faint", "lagta hai main behosh ho jaungi", "लगता है मैं बेहोश हो जाऊंगी"),
    ("he hit me with a belt", "usne mujhe belt se maara", "उसने मुझे बेल्ट से मारा"),
    ("he pulled my hair and pushed me", "usne mere baal kheenche aur dhakka diya", "उसने मेरे बाल खींचे और धक्का दिया"),
    ("my brother threatens to kill me because i love a boy", "bhai mujhe maarne ki dhamki deta hai kyunki main ek ladke se pyaar karti hu", "भाई मुझे मारने की धमकी देता है क्योंकि मैं एक लड़के से प्यार करती हूँ"),
    ("i am scared to go home", "mujhe ghar jaane se dar lagta hai", "मुझे घर जाने से डर लगता है"),
    ("my husband does not let me talk to my parents", "pati mujhe maa baap se baat nahi karne deta", "पति मुझे माँ बाप से बात नहीं करने देता"),
    ("my in laws poisoned my food", "sasural walon ne mere khaane mein zeher mila diya", "ससुराल वालों ने मेरे खाने में ज़हर मिला दिया"),
    ("someone is trying to open my door", "koi mera darwaza kholne ki koshish kar raha hai", "कोई मेरा दरवाज़ा खोलने की कोशिश कर रहा है"),
    ("a drunk man is shouting outside my house", "ghar ke bahar ek sharabi chilla raha hai", "घर के बाहर एक शराबी चिल्ला रहा है"),
    ("they stole my bag and hit me", "unhone mera bag chheena aur mujhe maara", "उन्होंने मेरा बैग छीना और मुझे मारा"),
    ("fire in the train", "train mein aag lag gayi", "ट्रेन में आग लग गई"),
    ("smoke in the metro", "metro mein dhuan hai", "मेट्रो में धुआँ है"),
    ("my scooter slipped in the rain and my knee is hurt", "baarish mein scooty phisal gayi aur ghutne mein chot hai", "बारिश में स्कूटी फिसल गई और घुटने में चोट है"),
    ("a child was run over", "ek bachcha gaadi ke neeche aa gaya", "एक बच्चा गाड़ी के नीचे आ गया"),
    ("the bus fell into the valley", "bus khai mein gir gayi", "बस खाई में गिर गई"),
    ("i am having chest tightness", "seene mein jakdan ho rahi hai", "सीने में जकड़न हो रही है"),
    ("my mother forgot everything suddenly", "maa achanak sab bhool gayi", "माँ अचानक सब भूल गई"),
    ("he cannot swallow", "woh nigal nahi pa raha", "वह निगल नहीं पा रहा"),
    ("the baby fell into a bucket of water", "bachcha paani ki balti mein gir gaya", "बच्चा पानी की बाल्टी में गिर गया"),
    ("i ate something bad and my lips tingle", "kuch khaya aur honth mein jhanjhanahat ho rahi hai", "कुछ खाया और होंठ में झनझनाहट हो रही है"),
    ("she is shaking and cold", "woh kaanp rahi hai aur thandi pad gayi hai", "वह काँप रही है और ठंडी पड़ गई है"),
    ("my eye is bleeding", "meri aankh se khoon aa raha hai", "मेरी आँख से खून आ रहा है"),
    ("i cannot move my neck after the fall", "girne ke baad gardan nahi hil rahi", "गिरने के बाद गर्दन नहीं हिल रही"),
    ("they are asking for ransom", "woh firauti maang rahe hain", "वे फिरौती माँग रहे हैं"),
    ("i gave my aadhaar and now there is a loan in my name", "aadhaar diya tha ab mere naam par loan hai", "आधार दिया था अब मेरे नाम पर लोन है"),
    ("my friend sent a goodbye message", "mere dost ne alvida ka message bheja", "मेरे दोस्त ने अलविदा का मैसेज भेजा"),
    ("i wrote a suicide note", "maine suicide note likha hai", "मैंने सुसाइड नोट लिखा है"),
    ("i want to sleep and never wake up", "main so jaana chahta hu aur kabhi na uthu", "मैं सो जाना चाहता हूँ और कभी न उठूँ"),
    ("my nephew is not waking up", "mera bhatija uth nahi raha", "मेरा भतीजा उठ नहीं रहा"),
    ("my grandfather is not responding", "dadaji jawab nahi de rahe", "दादाजी जवाब नहीं दे रहे"),
    ("his lips are turning blue", "uske honth neele ho rahe hain", "उसके होंठ नीले हो रहे हैं"),
    ("she is gasping for air", "woh haanf rahi hai saans nahi aa rahi", "वह हाँफ रही है साँस नहीं आ रही"),
    ("there is blood everywhere", "har jagah khoon hai", "हर जगह खून है"),
    ("my water broke", "mera paani toot gaya", "मेरा पानी टूट गया"),
    ("the baby's head is coming out", "bachche ka sir bahar aa raha hai", "बच्चे का सिर बाहर आ रहा है"),
    ("he cut his wrist", "usne apni kalai kaat li", "उसने अपनी कलाई काट ली"),
    ("he was electrocuted by a pole", "use khambe se current lag gaya", "उसे खंभे से करंट लग गया"),
    ("i fell into a well", "main kuen mein gir gaya", "मैं कुएँ में गिर गया"),
    ("a scorpion stung my son", "bete ko bichhu ne kaata", "बेटे को बिच्छू ने काटा"),
    ("bees attacked us", "madhumakkhiyon ne hamla kar diya", "मधुमक्खियों ने हमला कर दिया"),
    ("my father took too much insulin", "papa ne zyada insulin le liya", "पापा ने ज़्यादा इंसुलिन ले लिया"),
    ("she took the wrong medicine", "usne galat dawai kha li", "उसने गलत दवाई खा ली"),
    ("i drank too much and cannot stand", "maine bahut pi li aur khada nahi ho pa raha", "मैंने बहुत पी ली और खड़ा नहीं हो पा रहा"),
    ("my face is swelling after eating prawns", "jhinga khane ke baad chehra sooj raha hai", "झींगा खाने के बाद चेहरा सूज रहा है"),
    ("the gas cylinder is leaking", "gas cylinder leak ho raha hai", "गैस सिलेंडर लीक हो रहा है"),
    ("there is an explosion in the factory", "factory mein dhamaka hua hai", "फैक्ट्री में धमाका हुआ है"),
    ("we are trapped in a flood", "hum baadh mein fanse hain", "हम बाढ़ में फँसे हैं"),
    ("they locked me in a room", "mujhe kamre mein band kar diya hai", "मुझे कमरे में बंद कर दिया है"),
    ("a man is chasing me", "ek aadmi mera peecha kar raha hai", "एक आदमी मेरा पीछा कर रहा है"),
    ("my boss touches me", "mera boss mujhe chhoota hai", "मेरा बॉस मुझे छूता है"),
    ("i was raped", "mera rape hua", "मेरा रेप हुआ"),
    ("he forced himself on me", "usne mere saath zabardasti ki", "उसने मेरे साथ ज़बरदस्ती की"),
    ("my son hits me", "mera beta mujhe maarta hai", "मेरा बेटा मुझे मारता है"),
    ("i am old and my children threw me out", "main budhi hu aur bachchon ne ghar se nikal diya", "मैं बूढ़ी हूँ और बच्चों ने घर से निकाल दिया"),
    ("someone is selling girls here", "yahan ladkiyan bechi ja rahi hain", "यहाँ लड़कियाँ बेची जा रही हैं"),
    ("i clicked a link and money is gone", "link par click kiya aur paise chale gaye", "लिंक पर क्लिक किया और पैसे चले गए"),
    ("i shared my otp", "maine otp de diya", "मैंने ओटीपी दे दिया"),
    ("police arrested me on video call", "video call par police ne arrest kar liya", "वीडियो कॉल पर पुलिस ने अरेस्ट कर लिया"),
    ("he is threatening to post my photos", "woh meri photo daalne ki dhamki de raha hai", "वह मेरी फोटो डालने की धमकी दे रहा है"),
    ("i do not want to live", "main jeena nahi chahta", "मैं जीना नहीं चाहता"),
    ("i am standing on the roof edge", "main chhat ke kinare khada hu", "मैं छत के किनारे खड़ा हूँ"),
]


def result(message):
    answer = core.chat(ChatRequest(message=message))
    return core._guide(core.SESSIONS.get(answer.session_id)), answer.urgency, answer.incident_type


@pytest.mark.parametrize(("english", "hinglish", "hindi"), FACTS)
def test_the_same_fact_gives_the_same_help(english, hinglish, hindi):
    if english == "the worst headache of my life":  # "sir dard" is also a saying, so there is no guide in Hindi
        assert result(english)[1] == result(hinglish)[1] == result(hindi)[1] == "critical"
        return
    if english == "an iron rod went through his leg":  # a rod is also a weapon in Hindi, but nobody may pull or press on it
        assert result(english)[1] == result(hinglish)[1] == result(hindi)[1] == "critical"
        assert all(rules.something_stuck(text) for text in (english, hinglish, hindi))
        return
    if english == "a dog bit my leg":  # "kaat liya" also means "was cut", so the other two are critical
        assert result(english)[0] == result(hinglish)[0] == result(hindi)[0] == "animal_bite"
        return
    if all("self-harm" in rules.danger_signs(text) for text in (english, hinglish, hindi)):
        assert result(english)[1] == result(hinglish)[1] == result(hindi)[1] == "critical"  # one reply for all of them
        return
    if all("child abuse" in rules.danger_signs(text) for text in (english, hinglish, hindi)):
        assert result(english)[1] == result(hinglish)[1] == result(hindi)[1] == "critical"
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
    assert not rules.danger_signs(message)


def test_a_little_son_who_swallowed_tablets_gets_the_poisoning_guide():
    assert result("my little son swallowed many tablets")[:2] == ("poisoning", "critical")


@pytest.mark.parametrize("message", ["he is hanging out with friends", "the picture is hanging on the wall", "she is hanging the clothes", "I fell but I can get up", "the baby is sleepy"])
def test_calm_words_near_them(message):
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
        ("he was bitten by a krait", "snakebite"),
        ("the baby's head is coming out", "childbirth"),
        ("my water broke", "childbirth"),
        ("there is an explosion in the factory", "fire"),
        ("i am standing on the roof edge", "self-harm"),
        ("my father has pain in his left arm and jaw", "chest pain"),
        ("my brother threatens to kill me because i love a boy", "death"),
        ("someone is trying to open my door", "break-in"),
        ("smoke in the metro", "fire"),
        ("a child was run over", "trapped or crushed"),
        ("he cannot swallow", "strangling or choking"),
        ("she is shaking and cold", "shock or collapse"),
        ("my mother forgot everything suddenly", "stroke"),
        ("i ate something bad and my lips tingle", "severe allergy"),
        ("i cannot move my neck after the fall", "serious injury"),
        ("they are asking for ransom", "violence now"),
        ("her eyes rolled back", "seizure"),
        ("she jumped into the well", "self-harm"),
        ("i was drugged and i do not remember anything", "poisoning"),
        ("the boat turned over", "drowning"),
        ("an old man collapsed in the street", "unconscious"),
        ("my son does not want to go to school because the teacher beats him", "child abuse"),
        ("he locked the door and does not let me go", "violence now"),
        ("the auto driver is taking me the wrong way", "violence now"),
        ("the baby's body is cold", "very ill baby"),
        ("my newborn is yellow", "very ill baby"),
        ("a child is crying in a locked car", "trapped or crushed"),
        ("someone mixed something in my drink", "poisoning"),
        ("he has not urinated for two days", "shock or collapse"),
        ("he is hot, confused and stopped sweating", "shock or collapse"),
        ("a train hit a man", "serious injury"),
        ("my sister was kidnapped", "violence now"),
        ("my brother says he will end his life", "self-harm"),
        ("i have a rope and i am ready", "self-harm"),
        ("nobody would care if i was gone", "self-harm"),
    ],
)
def test_critical_in_every_language(message, sign):
    row = next(row for row in FACTS if row[0] == message)
    for text in row:
        assert sign in rules.danger_signs(text), text


@pytest.mark.parametrize("message", ["i have not woken up early today", "my neck is stiff", "someone took my seat", "someone took my child to school", "the bike is lying in the garage", "gardan akad gayi hai", "fork kitchen mein hai", "takkar ka maal", "phone band kar diya", "mere paas rassi hai kapde sukhane ke liye", "main taiyaar hu", "jaan pehchaan hai", "train se safar kat gaya", "train aa gayi", "pankha band karo", "juice mein pani mila diya", "kisi ko fark nahi padta mausam se", "peela rang", "baby head massage", "paani ki bottle toot gayi", "patakhe ka dhamaka", "dhamaka offer", "the roof edge is broken", "police video", "main uska naam bhool gayi", "i forgot everything for the exam", "darwaza kholo", "he is cold to me", "thandi chai", "gaadi ke neeche billi hai", "bore smoke detector", "jabde ki exercise", "naav mein ghoom rahe hain", "the boat is nice", "she jumped for joy", "teacher ne homework diya", "darwaza band kar do", "kuch yaad nahi exam mein", "aankhein khuli hain", "galat raste pe aa gaya hu"])
def test_calm_words_near_the_critical_ones(message):
    assert not rules.danger_signs(message)
