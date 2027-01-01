"""Danger rules made of two parts: what happened, and what it did. Must not import FastAPI.

Each part is a wide group of words, in either order and in three languages. So a new sentence is found if both ideas
are in it. Written after the first score of unseen set B, see docs/UNSEEN_SCORES.md. They can only add danger.
"""

import re

from app.danger_for_guides import DIABETES
from app.text import words


def _both(one: str, two: str, between: int = 6) -> str:
    return rf"(?:{one}~{between} {two}|{two}~{between} {one})"  # the brackets keep both halves together


_THROAT = r"(?:throat|neck|windpipe|gal[aei]|गल[ाेी])"
_FOOD = (
    r"(?:food|meat|chicken|fish|bone|bread|roti|rice|apple|grape|nut|candy|sweet|toffee|piece|tukd[ae]|khaa?na|haddi|kaanta|laddo+|paan"
    r"|खाना|रोटी|हड्डी|टॉफी|लड्डू|टुकड़[ाे]|कांटा)"
)
_STUCK = r"(?:stuck|lodged|blocked|jammed|atak\S*|atk\S*|ph?an?s\S*|fa+n?s\S*|अटक\S*|फंस\S*|फस\S*)"
_HOLDS = r"(?:clutch\S*|grab\S*|hold\S*|point\S*|pakad\S*|pakd\S*|पकड़\S*)"
_CHEST = r"(?:chest|see?n[ae]|chh?aa?ti|सीन[ाे]|छाती)"
_CHEST_FEELS = (
    r"(?:squeez\S*|crush\S*|tight\S*|pressure|heav\S*|burn\S*|elephant|bhaa?ri|dabaa?v|dabaa?w|jakad\S*|jal\S*|भारी|दबाव|जकड़\S*|जलन)"
)
_SWEATS = r"(?:sweat\S*|pas+(?:i|ee?)n\S*|पसीन\S*)"
_SMALL_CHILD = (
    r"(?:toddler|baby|child|kid|son|daughter|infant|(?:[1-6]|one|two|three|four|five|six) year old|bac+h+\S*|bet[aei]|munn[ai]|बच्च\S*|बेट[ाेी]|मुन्न[ाी])"
)
_MEDICINE = r"(?:medicines?|pills?|tablets?|syrup|capsules?|dawaa?\S*|dawai\S*|goliyaa?n?|goli|दवा\S*|गोलिय\S*|गोली|सिरप|टैबलेट)"
_TOOK_IT = (
    r"(?:missing|empty|open\S*|got into|got hold|swallow\S*|chew\S*|ate|eaten|drank|khaa?li|kha (?:li|liya|gaya|gayi|gya|gyi)|pi (?:li|liya|gaya|gayi)|nig[ae]?l\S*|खाली"
    r"|खा (?:ली|लिया|गया|गई)|पी (?:ली|लिया|गया|गई)|निगल\S*)"
)
_WATER = (
    r"(?:water|river|canal|pool|lake|pond|well|sea|beach|swimming|nahar|nehar|nadi|taa?laa?b|kuaa?n|kue|samundar|paa?ni|नहर|नदी|तालाब|कुएं|कुआं|समुद्र|पानी)"
)
_NOT_UP = (
    r"(?:(?:not|hasnt|havent|didnt|never|isnt|wont)~2 (?:come|coming|came|surfac\S*) (?:up|back|out)|went under|gone under|swept away|baa?har <no>~2 (?:aa|nik)\S*"
    r"|(?:upar|ooper|oopar) <no>~2 (?:aa)\S*|beh (?:<gone>)|बह (?:<gone>)|(?:ऊपर|बाहर) नहीं~2 (?:आ|निकल)\S*|dikh <no>~1 <raha>|दिख नहीं~1 रह\S*)"
)
_BAD_SMELL = r"(?:smell\S*|stink\S*|odou?r|badbu\S*|badboo\S*|boo|gandh|mehak|बदबू|बू|गंध|महक)"
_GAS_THING = r"(?:regulator|gas stove|burner|gas (?:knob|pipe)|chulh[ae]|रेगुलेटर|चूल्ह[ाे]|बर्नर)"
_KITCHEN = r"(?:kitchen|kichen|rasoi|किचन|रसोई)"
_LEFT_OPEN = r"(?:left (?:on|open)|khul[aei] (?:reh|chh?oo?t|chh?od|hai|tha)\S*|(?:band karna|off karna) bhool\S*|खुल[ाेी] (?:रह|छूट|छोड़|है|था)\S*)"
_BEHIND = (
    r"(?:(?:mere|humare|hamare) p(?:ee|i)c+hh?[ey](?: p(?:ee|i)c+hh?[ey])?|(?:मेरे|हमारे) पीछे(?: पीछे)?|(?:right |walking |driving )?behind (?:me|us))"
)
_COMES = (
    r"(?:aa <raha>|aa rahe|lag[ae] (?:hai|hain|hua|hue|h)|pad[ae] (?:hai|hain|h)|chal <raha>|daud\S*|आ <raha>|लग[ाे] (?:है|हैं|हुआ|हुए)|पड़[ाे] (?:है|हैं)|दौड़\S*"
    r"|for (?:ten|\d+|some|a few) (?:min\S*|streets)|since|everywhere|keeps? (?:turning|walking|coming)|wont (?:go|leave))"
)
_SUNSAAN = r"(?:sunsaa?n|veeraa?n|andher\S*|deserted|empty (?:road|street)|dark (?:road|street|lane)|सुनसान|वीरान|अंधेर\S*)"
_FACE = r"(?:face|lips?|tongue|eyes?|mouth|muu?n?h|chehr\S*|honth\S*|jeebh|aa?nkh\S*|मुंह|चेहर\S*|होंठ\S*|जीभ|आंख\S*)"
_SWELLS = r"(?:swell\S*|swollen|puff\S*|soo?j\S*|soojan|phool\S*|सूज\S*|फूल\S*)"
_AFTER_FOOD = (
    r"(?:prawns?|shrimps?|peanuts?|nuts?|egg|fish|milk|medicine|injection|sting|bee|wasp|khaa?ne ke baa?d|khaa?te hi|dawaa?i?|jhee?nga|moongfali|anda|machh?li|madhumakkhi"
    r"|खाने के बाद|खाते ही|दवा\S*|झींगा|मूंगफली|अंडा|मछली|मधुमक्खी|इंजेक्शन)"
)
_CLOSES = (
    r"(?:clos(?:ing|es|ed)(?: up)?|(?:band|tight) ho\S*(?: <raha>| <gone>)?|बंद हो\S*(?: <raha>| <gone>)?|choke hoo?\S*)"
)
_HIGH_PLACE = (
    r"(?:rail(?:ing)?s?|ledge|parapet|roof|terrace|balcony|bridge|flyover|window|\d+(?:th|rd|nd|st) floor|chh?at|chh?ajj[ae]|pul|mundh?er|tower|tanki"
    r"|रेलिंग|छत|छज्ज[ाे]|पुल|मुंडेर|बालकनी|टंकी|टावर)"
)
_WILL_JUMP = (
    r"(?:(?:going to|gonna|will|wants to|want to|threaten\S*(?: to)?|about to|says?~3) jump|ready to jump|kood (?:jaa?\S*|raha|rahi|dung\S*|ne)|koodn[ae]|koodung\S*|कूद (?:जा\S*|रह\S*)|कूदन[ाे]|कूदूंग\S*)"
)
_CHILD_WORD = (
    r"(?:bhaa?nji|bhaa?nja|bhatee?j[aei]|bet[aei]|behen|bahan|bac+h+\S*|ladki|poti|niece|nephew|daughter|son|sister|student|child|kid|girl|boy"
    r"|भांजी|भांजा|भतीज[ाेी]|बेट[ाेी]|बहन|बच्च\S*|लड़की|पोती)"
)
_WRONG_TOUCH = (
    r"(?:gala?t (?:jagah|jagha|tar?ee?ke|tarah)~3 (?:haa?th|chh?u\S*|chh?oo?t[aei]|touch\S*)|private parts?~3 (?:touch\S*|haa?th|chh?u\S*|chh?oo?t[aei])|touch\S*~4 (?:private|inappropriate\S*|wrong(?:ly)?|under (?:her|his) \S+)"
    r"|inappropriate\S* touch\S*|गलत (?:जगह|तरीके|तरह)~3 (?:हाथ|छू\S*|छु\S*|टच\S*)|प्राइवेट पार्ट\S*~3 (?:हाथ|छू\S*|टच\S*))"
)
_ODD = (
    r"(?:confus\S*|nonsense|rambl\S*|weird|strange\S*|odd|(?:ajee?b|ulti seedhi|ulti pulti|bahki)~3 (?:baa?t\S*|harkat\S*|bol\S*|behav\S*)|pas+ee?na|sweat\S*|gir (?:<gone>|pad\S*)|collaps\S*"
    r"|(?:अजीब|उल्टी सीधी|बहकी)~3 (?:बात\S*|हरकत\S*|बोल\S*)|गिर (?:<gone>|पड़\S*))"
)
_HEAD = r"(?:head|skull|forehead|sir|sar|khopdi|maath[ae]|सिर|सर|खोपड़ी|माथ[ाे])"
_STRUCK = r"(?:fell|hit|struck|lag\S*|gir\S*|takra\S*|chot|bang\S*|bump\S*|लग\S*|गिर\S*|टकरा\S*|चोट)"
_BAD_SIGHT = (
    r"(?:blur\S*|double|cant see|cannot see|seeing stars|dhundh?l\S*|(?:do do|<no>) dikh\S*|dikh <no>|dikhai <no>|धुंधल\S*|(?:दो दो|नहीं) दिख\S*|दिखाई नहीं)"
)
_HIT_ME = r"(?:maa?r(?:t|a|e|i|ne|ta|te|ti)?\S*|pee?t\S*|beat\S*|hit\S*|मार\S*|पीट\S*)"
_SHUT_IN = r"(?:(?:kamr\S*|ghar) (?:mein|me|mai) (?:band|bandh)|(?:कमर\S*|घर) में बंद|lock\S* (?:me|her|us)~2 (?:in|inside|up|room))"
_VEHICLE = r"(?:car|bus|truck|auto|rickshaw|tempo|van|jeep|tractor|lorry|gaa?di|बस|ट्रक|ऑटो|रिक्शा|टेंपो|जीप|ट्रैक्टर|गाड़ी|कार)"
_OVERTURNED = r"(?:overturn\S*|toppled|flipped|upside down|rolled over|palat\S*|palt\S*|ulat\S*|पलट\S*|उलट\S*)"
_UNDER_IT = r"(?:(?:people|someone|somebody|passengers?|family|kids?|children|log) (?:are |is )?(?:inside|andar)|pinned|trapped|under (?:it|the \S+)|stuck|crushed|dab\S*|dub\S*|ph?an?s\S*|fa+n?s\S*|दब\S*|फंस\S*|फस\S*)"

FOOD_IN_THROAT = rf"{_both(_FOOD, _STUCK, 4)}~9 {_THROAT}|{_THROAT}~9 {_both(_FOOD, _STUCK, 4)}"

_RASH = r"(?:hives|rash(?:es)?|daa?ne|khujli|itch\S*|दाने|खुजली|चकत्ते)"
_NO_AIR_OR_VOICE = (
    r"(?:(?:barely|hardly|cant|cannot|not|unable to)~1 (?:talk\S*|speak\S*|breath\S*|swallow\S*)|wheez\S*|hoarse|(?:bol|saa?ns|निगल|बोल|सांस)~3 (?:<no>|dikkat|दिक्कत))"
)
_BODY = r"(?:shar[ie]+r|badan|body|haa?th pair|haa?th paa?nv|शरीर|बदन|हाथ पैर|हाथ पांव)"
_JERKS = r"(?:jhatk[ae]\S*|jerk\S*|twitch\S*|convuls\S*|akad\S*|akda\S*|झटक\S*|अकड़\S*)"

_HOT_LIQUID = (
    r"(?:(?:hot|boiling|garam|khaul\S*|ubal\S*|गरम|गर्म|खौल\S*|उबल\S*)~1 (?:oil|water|milk|tea|coffee|soup|tel|paa?ni|doodh|chai|dal|तेल|पानी|दूध|चाय|दाल))"
)
_FACE_OR_GROIN = r"(?:face|eyes?|private parts?|chest|chehr\S*|aa?nkh\S*|chh?aa?ti|चेहर\S*|आंख\S*|छाती)"
_BIRTH = r"(?:delivery|labou?r(?! (?:court|camp|law|card) )|prasav|bachcha hone|डिलीवरी|प्रसव|लेबर)"

_FUEL = r"(?:petrol|kerosene|diesel|mitti ka tel|पेट्रोल|केरोसिन|डीज़ल|मिट्टी का तेल)"
_POURED = r"(?:pour\S*|threw|throw\S*|daa?l\S*|chhidk\S*|chhidak\S*|phenk\S*|डाल\S*|छिड़क\S*|फेंक\S*)"
_ON_ME_OR_THEM = r"(?:on (?:me|us|him|her|them)|(?:mujh|hum|us|un) ?p(?:ar|e)|(?:मुझ|हम|उस|उन) ?पर)"
_ON_MYSELF = r"(?:on (?:my|him|her)self|khud p(?:ar|e)|apne upar|खुद पर|ख़ुद पर|अपने ऊपर)"

_PILLS = r"(?:pills?|tablets?|capsules?|medicines?|paracetamols?|crocin|dolo|calpol|goli|goliyaa?n?|dawaa?\S*|dawai\S*|गोली|गोलिय\S*|टैबलेट|दवा\S*)"
# Five or more. One to four can be a normal dose.
_MANY = (
    r"(?:[5-9]|[1-9]\d+|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred|paanch|chhe|saat|aath|nau|das|bees|tees|pachaas"
    r"|पांच|छह|सात|आठ|नौ|दस|बीस|तीस|चालीस|पचास)"
)
_WHOLE_PACK = (
    r"(?:(?:whole|full|entire|all the) (?:strip|bottle|pack(?:et)?|box)|handful|bunch of (?:pills|tablets)|(?:poor[aie]|pur[aie]) (?:strip|patt[aie]|bottle|shee?shi)"
    r"|(?:पूर[ाीे]) (?:स्ट्रिप|पत्त[ाीे]|बोतल|शीशी))"
)
_TOOK = r"(?:took|taken|swallowed|ate|eaten|had)"
_ATE_IT = r"(?:kha|le|nigal|खा|ले|निगल) (?:l[iey]\S*|liya|lia|<gone>|chuk\S*|ली\S*|लिया|<gone>|चुक\S*)"
_WEAK = r"(?:sleepy|drowsy|limp|floppy|weak|sust|susta|सुस्त|कमजोर)"

# A fall from a height. A thing that falls is taken out in app/rules.py, see THING_FELL.
_HEIGHT = r"(?:roof|rooftop|terrace|balcony|building|floor|ladder|tree|cliff|scaffolding|window)"
_HEIGHT_HI = r"(?:chh?at|chh?ajj[ae]|balcony|terrace|building|imaa?rat|manzil|floor|ped|khidki|छत|छज्ज[ाे]|बालकनी|इमारत|बिल्डिंग|मंजिल|पेड़|खिड़की)"
_FALLS_HI = r"(?:gir|गिर) (?:<gone>|pad\S*|पड़\S*|chuk\S*|चुक\S*)"
THING_FELL = (
    r"(?:phone|mobile|gaml\S*|pots?|bricks?|kapd\S*|clothes|ball|gend|bag|leaf|leaves|patt[aei]|aam|fruits?|kite|patang|tiles?|bottle|toy|khilon\S*"
    r"|फोन|मोबाइल|गमल\S*|कपड़\S*|गेंद|पत्त\S*|आम|पतंग|बैग)~5 (?:fell|fallen|gir|गिर)"
)

# An emergency too, but not a stroke of the brain: the stroke guide would be wrong. The name of the sign is one that the API already has.
# --- the guides of 24 December 2026. app/guide_rules.py uses the same words.
_CHEMICAL = (
    r"(?:acid|teza+b|chemicals?|kemikal|bleach|phenyl|harpic|caustic\S*|(?:toilet|drain|oven|floor|bathroom) cleaner"
    r"|तेजाब|एसिड|केमिकल|रसायन|ब्लीच|फिनाइल|हार्पिक)"
)
_SKIN = (
    r"(?:skin|body|hands?|palms?|arms?|legs?|foot|feet|face|neck|chest|back|stomach|fingers?|haa?th\S*|pair\S*|chehr\S*|baa?ju|shar[ie]+r|badan"
    r"|हाथ\S*|पैर\S*|चेहर\S*|बाजू|शरीर|बदन|त्वचा)"
)
_ON_SOMEONE = r"(?:me|him|us|them|someone|people|(?:my|his|her|a|the) (?:\S+ ){0,3}(?:son|daughter|child|wife|sister|brother|mother|father|friend|girl|boy|woman|man)|her(?= (?:$|(?:and|at|by|in|when|while|now|please|yesterday|today) )))"
_ON_HI = r"(?:par|pe|pr|upar|पर|पे|ऊपर)"
CHEMICAL_ON_SKIN = (
    rf"{_CHEMICAL}~5 (?:on|onto|over)~3 {_SKIN}|{_CHEMICAL}~4 (?:on|onto|over|at) {_ON_SOMEONE}|{_CHEMICAL}~3 {_SKIN} {_ON_HI}|{_SKIN} {_ON_HI}~3 {_CHEMICAL}"
    rf"|(?:mujh|us|un|uske|mere|kisi|मुझ|उस|उन|उसके|मेरे|किसी) {_ON_HI}~2 {_CHEMICAL}"
    rf"|(?:{_CHEMICAL}|cement|सीमेंट)~3 (?:burn(?:s|t|ed)?(?! pile )|jal\S*|जल\S*)|burn\S* (?:by|from|with)~1 {_CHEMICAL}|acid attack|attack\S*~3 (?:with|by|using) {_CHEMICAL}"
)
CHEMICAL_IN_EYE = _both(
    rf"(?:{_CHEMICAL}|cleaner|cement|lime|chuna|choona|petrol|kerosene|detergent|sanitizer|pesticide|keetnashak|चूना|सीमेंट|पेट्रोल|कीटनाशक)", r"(?:eyes?(?! on )|aa?nkh\S*|आंख\S*)", 8
)
ASTHMA = r"(?:asthma\S*|asthama|dama|dame(?= (?:ka|ki) )|अस्थमा|दमा|दमे)"
ASTHMA_ATTACK = _both(ASTHMA, r"(?:attack|अटैक|daura|दौरा)", 3)
_NO_INHALER = r"(?:(?:no|without|forgot|lost|dont have)~2 inhaler|(?:inhaler|इनहेलर)~2 (?:khatam|finished|empty|<no>|खत्म|not working))"
_CANNOT_SPEAK = r"(?:(?:cant|cannot|not|unable to|barely|hardly)~1 (?:speak|talk|breathe)\S*|(?:bol|बोल)~1 <no>)"
_HOT_DAY = r"(?:in the (?:sun|heat)|from the heat|heat ?wave|garmi|dhoop|गर्मी|धूप)"
HEAT_AND_CONFUSED = _both(_HOT_DAY, r"(?:confus\S*|talking nonsense|behki\S*|uljhan|बहकी\S*|उलझन)", 6)
HOT_AND_CONFUSED = r"(?:he|she|hes|shes)(?: is| feels)? (?:very|so|too|really) hot~3 confus\S*|(?:garmi|loo|dhoop|गर्मी|लू|धूप)~3 (?:lag|laga|लग)~4 (?:behki|behak\S*|बहकी|बहक\S*)"
# An age, and not "2 months ago" or "for 2 months".
_OLD = r"(?:old|(?:ka|ki|ke|का|की|के)(?! (?:baad|bad|andar|liye|pehle|बाद|अंदर|लिए|पहले) ))"
_WEEKS_OLD = (
    rf"(?:newborn|new born|navjaa?t|नवजात|(?:[12]|one|two|ek|do|एक|दो) (?:months?|mahin\S*|महीन\S*|माह) {_OLD}|(?:\d+|one|two|three|few) (?:days?|weeks?|din|hafte|दिन|हफ्ते) {_OLD})"
)
_THREE_TO_SIX = rf"(?:(?:[3-6]|three|four|five|six|teen|char|paa?nch|chh?e|तीन|चार|पांच|छह) (?:months?|mahin\S*|महीन\S*|माह) {_OLD})"
FEVER = r"(?:fever|bukhaa?r|temperature|बुखार)"

HEAT_STROKE = r"(?:heat|sun) ?strokes?|loo lag\S*|लू लग\S*|हीट ?स्ट्रोक|सन ?स्ट्रोक"

_WIRE = r"(?:wires?|cable|taa?r|तार)"
_TOUCHED = r"(?:touch\S*|held|grabbed|chh?u\S*|pakd\S*|छु\S*|छू\S*|पकड़\S*)"
_STUCK_TO_IT = r"(?:stuck|chipa?k\S*|चिपक\S*)"
_CURRENT = r"(?:current|electric\S*|करंट|बिजली)"
# Without a height: only when nothing playful follows, as in "jump on the trampoline".
_JUMPS = r"(?:im|i|hes|he|shes|she|they|friend|brother|sister|son|daughter|husband|wife|man|woman|boy|girl|someone|somebody)~3 (?:going to|gonna|will|wants to|want to|about to|ready to) jump(?= (?:$|off |now |please |pls |plz |help |someone |what ))"
_CAR = r"(?:car|gaa?di|van|कार|गाड़ी)"
_IN_CAR = rf"(?:{_CHILD_WORD}|bab(?:y|ies)|toddler|infant|kids?|शिशु)"
_LOCKED = r"(?:locked(?! (?:the|my|our) (?:car|van))|trapped|stuck|band|lock|बंद|लॉक)"

# Disasters. The API has no name of its own for them: people may be trapped, or must get out as in a fire.
# High sugar is the opposite of low sugar: the guide that gives sugar would do harm (see HIGH_SUGAR in guide_rules).
HIGH_SUGAR = (
    r"(?:(?:sugar|glucose|शुगर)~4 [2-9]\d\d|[2-9]\d\d~1 (?:sugar|glucose)|(?:high|raised|uncontrolled) (?:blood )?(?:sugar|glucose)"
    r"|(?:sugar|glucose|शुगर)~3 (?:high|badh\S*|badi|shoot\S*|हाई|बढ\S*)|(?:sugar|शुगर)~1 (?:zyada|jyada|ज्यादा)|hyperglyc\S*"
    # "Took insulin but did not eat" is low sugar, so "not" must stand next to taking the insulin.
    r"|(?:forgot|missed|skipped|ran out of)~3 insulin|(?:no|without) insulin"
    r"|(?:insulin|इंसुलिन) (?:(?:lena|lagana|लेना|लगाना) )?(?:bhool\S*|miss\S*|भूल\S*|<no>~1 (?:li\S*|le|lag\S*|ली|लिय\S*|ले|लग\S*)))"
)
_VERY_UNWELL = (
    r"(?:confus\S*|drowsy|sleepy|vomit\S*|throwing up|ulti|breath\S* fast|stomach pain|dizz\S*|chakkar|behk\S*|bahk\S*|sust|behos\S*"
    r"|उल्टी|चक्कर|बहक\S*|सुस्त|बेहोश\S*)"
)
_DISASTER = (
    r"(?:earth ?quake|bh?ukamp|land ?slide|flood\S*|baa+dh|stampede|bhagdad|भूकंप|भूस्खलन|बाढ|भगदड)"
)
_IT_HITS_US = (
    r"(?:stuck|trapped|people|roof|house|home|building|road|temple|station|water|entering|now|help|hurt|shaking|happening|here|we|us"
    r"|aa|aaya|aayi|mach\S*|ghar|paani|pani|log|phan?s\S*|fan?s\S*|आ|आया|आई|मच|घर|पानी|लोग|फंस\S*|फस\S*|मेले|सड़क)"
)
_TOXIC = r"(?:chlorine|ammonia|toxic|poison\S*|zehree?li|jehree?li|जहरीली)"
_DRIVER = r"(?:driver|cab|taxi|auto|uber|ola)"
_STRONG_DRINK = r"(?:whisk[ye]\S*|vodka|rum|alcohol|liquor|daaru|sharaa?b|शराब|दारू)"
_BODY_PART = r"(?:foot|leg|hand|arm|chest|neck|eye|stomach|thigh|head|back|cheek|palm|finger)"
_NUMB_MOUTH = r"(?:mouth|face|lips?|tongue)~3 numb"
_NO_SPEECH = r"(?:cant|cannot|can not|unable to|not able to)~1 (?:speak|talk)"

TWO_PARTS = {
    "child abuse": words(r"step ?(?:father|dad|brother|uncle)~2 (?:make|makes|made|making|ask|asks|asked|tells) me~1 (?:undress|strip|naked)|(?:make|makes|made|making|forces?|forced) me~1 (?:undress|strip naked)|(?:saute(?:le|la)|सौतेल[ाे]) \S+~2 (?:kapd\S*|कपड़\S*) (?:utar|utaar|उतर|उतार)\S*|i am 1[0-7] and~4 (?:marry(?:ing)? me|getting me married)"),
    "snakebite": words(r"(?:bitten|bit) by~2 (?:krait|cobra|viper|adder)|(?:krait|karait|cobra|viper|naag|करैत|कोबरा|वाइपर|नाग) (?:ne|ने)~3 (?:kaa?t|daa?s|काट|डस)\S*|(?:krait|cobra|viper)~2 (?:bit|bite|bites)"),
    "bleeding": words(r"(?:black|tarry|tar like) (?:stools?|poop|potty|motion)~3 (?:weak|dizzy|faint\S*|pale)|(?:kaa?l[aei]|काल[ाीे]) (?:mal|potty|latrine|stool|मल|पॉटी|लैट्रिन)~3 (?:kamzor\S*|chakkar|कमजोर\S*|चक्कर)", r"black vomit|vomit\S*~2 black|(?:kaali|kali|काली) (?:ulti|उल्टी)", r"(?:garbh|गर्भ)~1 (?:gir|गिर) (?:<gone>|gay\S*|गय\S*)|(?:having|had) a miscarriage"),
    "death": words(r"(?:marn[ae]|maa?rn[ae]|jaan se maa?rn[ae]|मारने|मारना) (?:ki|की) (?:dhamk\S*|धमक\S*)", r"(?:koi|कोई) (?:marr|mar|मर) <raha>"),
    "swallowed object": words(r"(?:has |have |just )?(?:eaten|ate|swallowed|gulped) (?:up |down )?(?:a |the |some |two |button |small |coin )*(?:battery|batteries|magnets?)|(?:battery|magnet)~3 (?:in|into) (?:his|her) mouth~4 (?:gone|swallowed|missing)", r"(?:ne|ने)~2 (?:battery|batteries|cell|chumbak|magnet|बैटरी|सेल|चुंबक|मैग्नेट)~1 (?:kha|khaa|nigal|खा|निगल)~1 (?:li|liya|le|<gone>|ली|लिया|<gone>)", r"swallowed something|(?:kuch|kucch|कुछ) (?:nigal|निगल)\S*", r"(?:son|daughter|child|baby|kid|toddler)~2 swallowed (?:a|an|the|some)(?! (?:food|meal|bite|sweet|medicine|pill|tablet)\S* )"),
    "unconscious": words(r"(?:bolte bolte|baa?t kar(?:te|ti) kar(?:te|ti)|chalte chalte|khade khade|baithe baithe|बोलते बोलते|बात करते करते|चलते चलते|खड़े खड़े|बैठे बैठे)~4 (?:gir|गिर) (?:<gone>|pad\S*|ga\S*|पड़\S*|ग\S*)", r"(?:slipped|fell|fallen)~6 (?:cannot|cant|can not|unable to|not able to) (?:get up|stand up|stand)", r"(?:he|she|they|father|mother|dad|mom|friend) (?:doesnt|does not|dont|isnt|is not|stopped) mov(?:e|ing)(?! (?:his|her|the|in|out|on|to|house|around) )", r"(?:budh\S*|buzurg|aa?dmi|aurat|बूढ़\S*|बुजुर्ग|आदमी|औरत)~2 (?:sadak|road|raste|zameen|सड़क|रोड|रास्ते|जमीन) (?:par|pe|पर|पे) (?:gir|pad|गिर|पड़)\S*", 
        r"(?:he|she|father|mother|son|daughter|friend|who)~1 (?:has not|hasnt|have not|didnt|did not|never) (?:woken|wake|waken)~1 up~4 (?:since|after|fall|fell|accident|yesterday|hours)",
        r"(?:girne|accident|chot|गिरने|चोट|एक्सीडेंट)~2 (?:ke baad|se|के बाद|से)~4 (?:uth\S*|jaag\S*|उठ\S*|जाग\S*)~1 <no>",
        r"(?:rider|cyclist|pedestrian|driver)~2 lying|(?:bike|cycle|scooty|gaa?di|बाइक|साइकिल|स्कूटी|गाड़ी) wa?a?l\S*~2 (?:sadak|road|zameen)~1 (?:par|pe) pad\S*|(?:बाइक|साइकिल|स्कूटी|गाड़ी) वाल\S*~2 (?:सड़क|रोड|जमीन)~1 (?:पर|पे) पड़\S*",
        r"(?:fell|fallen|collapsed)~8 (?:cant|cannot|can not|unable to|not able to|not) (?:get up|getting up|stand up)", r"vomit\S*~2 (?:while|in (?:his|her)) (?:asleep|sleep|sleeping)|(?:asleep|sleeping)~2 vomit\S*", r"(?:he|she|man|woman|boy|girl|someone|person|friend|father|mother|brother|sister)~2 lying (?:on|in)~2 (?:ground|floor|road|street|bathroom)"),
    "not breathing": words(
        r"(?:honth\S*|hoth\S*|chehr\S*|होंठ\S*|होठ\S*|चेहर\S*)~2 (?:neel[ae]|नील[ाे])",
        r"(?:tez|तेज)~1 (?:saa?ns|सांस)~1 (?:le|chal|ले|चल) <raha>|(?:saa?ns|सांस)~2 (?:tez|तेज)~1 (?:chal|chal rahi|चल)\S*",
        
        r"(?:oxygen|ऑक्सीजन)(?: (?:cylinder|tank|supply|machine|concentrator|सिलेंडर))?~2 (?:empty|finish\S*|over|ran out|running out|stopped|not working|khatam|khatm|band|खत्म|ख़त्म|बंद)|(?:out of|no) oxygen",
        r"(?:power|electricity|light|bijli)~2 (?:cut|gone|out|off|chali|nahi)~6 (?:oxygen|ventilator)",
        r"(?:saa?ns\S*|सांस\S*)~3 (?:dh(?:ee|i)mi|धीमी|उखड़\S*)", r"(?:saa?ns|सांस)~4 (?:ghar ?ghar\S*|gharghar\S*|घरघर\S*|घर्र\S*)"),
    "electric shock": words(
        r"(?:current|karant|bijli|करंट|बिजली) (?:ne|ने)~2 (?:pakad|pakd|jakad|पकड़|जकड़)\S*",
        r"(?:socket|plug|switch|board|सॉकेट|प्लग)~2 (?:mein|me|में)~2 (?:kaa?nta|kaa?nt[ae]|ungli|haa?th|chamma?ch|taar|pin|कांटा|उंगली|हाथ|चम्मच|तार|पिन)",
        r"(?:fingers?|hand|pin|spoon|nail|wire|fork)~2 (?:in|into|inside)~1 (?:electric )?(?:socket|plug ?point|switch ?board)|electric fence",
        r"electric(?:al)? burns?|(?:burn(?:t|ed|s)?|jal\S*)~5 (?:live wire|electric\S* wire|current)|(?:live|electric\S*) wire~5 burn(?:t|ed|s)?|burn(?:t|ed|s)?~5 from~1 wire",
        rf"{_TOUCHED}~2 (?:live|electric\S*) (?:wire|cable|pole)",
        rf"{_TOUCHED}~3 {_WIRE}~5 {_STUCK_TO_IT}|{_WIRE}~3 {_TOUCHED}~5 {_STUCK_TO_IT}",
        rf"stuck to~4 {_CURRENT}|{_CURRENT}~5 stuck to",
    ),
    "shock or collapse": words(
        r"(?:drank|drunk|alcohol|sharab|daru|शराब)~5 (?:he|she|they|is|hes|shes)~1 (?:cold|pale|blue)~3 (?:vomit\S*|throwing up|shak\S*)|(?:fever|bukhaa?r|बुखार)~5 (?:talk\S* (?:nonsense|rubbish)|nonsense|bad ?bad\S*|बड़बड़\S*)",
        r"(?:pregnan\S*|garbhvati|garbhwati|गर्भवती|प्रेग्नेंट)~6 (?:head ?ache|head~2 (?:hurts?|pain\S*|ach\S*)|(?:sir|sar)~2 dard|सिर~2 दर्द)~8 (?:spots|flashes|blurr\S*|dhabb\S*|dhundhl\S*|धब्ब\S*|धुंधल\S*)|(?:pregnan\S*|garbhvati|garbhwati|गर्भवती|प्रेग्नेंट)~6 (?:spots|flashes|blurr\S*|dhabb\S*|dhundhl\S*|धब्ब\S*|धुंधल\S*)~8 (?:head ?ache|head~2 (?:hurts?|pain\S*|ach\S*)|(?:sir|sar)~2 dard|सिर~2 दर्द)",
        r"(?:garmi|loo|dhoop|गर्मी|लू|धूप)~3 (?:lag|laga|लग)~4 (?:behki|behak\S*|confus\S*|ajeeb|बहकी|बहक\S*|अजीब)",
        r"(?:he|she|they|mother|father|mom|dad|baby|child)~2 (?:shaking|shivering|trembling)~2 cold|(?:he|she|baby|child|mother|father) (?:is |feels )?cold~2 (?:shaking|shivering|trembling|pale)",
        HEAT_STROKE,
        r"(?:hot|heat)~3 confused|stopped sweating|(?:sharir|badan|शरीर|बदन)~1 (?:garam|tap|गरम|गर्म|तप)~5 (?:behk\S*|bahk\S*|behos\S*|बहक\S*|बेहोश\S*)",
        r"(?:not|hasnt|havent|no)~1 (?:urinated|peed|passed urine|urine)~3 (?:days?|yesterday|24 hours)|(?:din|kal|दिन|कल) (?:se|से)~2 (?:peshaa?b|पेशाब)~1 <no>",
        r"(?:fever|bukh?aa?r|बुखार)~5 (?:stiff neck|neck~2 stiff|(?:gardan|गर्दन)~1 (?:akad|jakad|अकड़|जकड़)\S*)|stiff neck~4 fever|(?:gardan|गर्दन)~1 (?:akad|jakad|अकड़|जकड़)\S*~5 (?:bukh?aa?r|बुखार)",
        r"(?:bp|blood pressure|बीपी)~2 (?:gir|low|drop\S*|fell|गिर)~8 (?:andhera|chakkar|behosh|faint\S*|dizzy|अंधेरा|चक्कर)",
        # In India "attack aaya" is said for a heart attack or a fit. An attacker comes with "hamla" or "attack kiya".
        r"(?:ko|mujhe|को|मुझे) (?:(?!heart|dil|asthma|panic|हार्ट|दिल)\S+ )?(?:attack|अटैक) (?:aa?ya|aa? <gone>|aa? <raha>|aayi|आया|आ <gone>|आ <raha>)",
        r"(?:missed|skipped|no|without)~2 dialysis|dialysis~3 (?:missed|skipped|miss)",
        r"stiff neck~6 (?:confus\S*|drowsy|sleepy|rash|cant wake)|(?:confus\S*|drowsy|sleepy|rash)~6 stiff neck",
        r"skin~2 (?:grey|gray|pale|clammy)~2 cold|skin~2 cold~2 (?:grey|gray|pale|clammy)",
        _both(HIGH_SUGAR, _VERY_UNWELL, 9),
        # Not "electric shock": that guide is about a wire that is still live.
        r"(?:hit|struck) by~1 lightning|lightning (?:hit|struck) (?:me|him|her|us|them|my|a|the)(?! (?:tree|house|pole|building) )",
    ),
    "serious injury": words(
        r"(?:pair|pairon|taan?g\S*|haa?th|haathon|पैर|पैरों|टांग\S*|हाथ|हाथों)~1 (?:mehsoo?s|mahsoo?s|महसूस) (?:nahi|<no>)",
        r"(?:cant|cannot|can not|unable to) (?:move|turn)~1 neck|(?:girne|accident|chot|गिरने|एक्सीडेंट|चोट)~4 (?:gardan|kamar|गर्दन|कमर)~1 (?:nahi|<no>)~1 (?:hil|mud|हिल|मुड़)\S*",
        r"train~1 (?:hit|ran over|struck)|hit by~1 train|(?:train|ट्रेन) (?:ne|ने)~3 (?:takkar|kat|uda|टक्कर|कट|उड़ा)|(?:train|ट्रेन) (?:se|से) (?:kat|takra|कट|टकरा)",
        r"(?:macc?h?a+n|paa?d|scaffold\S*|imarat|building|pedh?|khamb[ae]|मचान|इमारत|बिल्डिंग|पेड़|खंभ[ाे]) (?:se|से)~1 (?:gir|गिर) (?:<gone>|ga\S*|pad\S*|ग\S*|पड़\S*)",
        r"(?:keel|saria|chaku|lakdi|कील|सरिया|चाकू|लकड़ी)~2 (?:aar ?paar|आर ?पार)",
        r"(?:haa?th|baa?ju|हाथ|बाजू)~2 (?:sunn?|सुन्न)",
        r"(?:saa?nd|bail|bhains|gaay|सांड|बैल|भैंस|गाय) (?:ne|ने)~3 (?:maa?r\S*|seeng|मार\S*|सींग)|gored by",
        r"(?:accident|crash|fell|hit|kick\S*|punch\S*)~9 (?:belly|stomach|abdomen|tummy)~2 (?:hard|swollen|rigid)",
        r"(?:fell|fallen|fall|accident|gir (?:<gone>|ga\S*)|गिर\S*)~8 (?:legs?|arms?|hands?|feet|foot|pair|haa?th|पैर|हाथ)~2 (?:numb|sunn?|सुन्न)",
        r"train~1 (?:accident|crash\S*|derail\S*)|derailed",
        r"(?:bus|truck|car|gaa?di|auto|train|tractor|jeep|बस|ट्रक|गाड़ी|ऑटो|ट्रेन|ट्रैक्टर)~2 (?:palat\S*|पलट\S*)",
        r"(?:see+d?h?iyo\S*|seedhi\S*|chh?at|stairs|roof|balcony|सीढ़ि\S*|छत) (?:se|से)~2 (?:dhakk\S*|dhakel\S*|धक्क\S*|धकेल\S*)|(?:pushed|threw) (?:me|him|her)~2 (?:stairs|roof|balcony|window)",
        r"(?:train|ट्रेन|रेल) (?:se|ke neeche|से|के नीचे)~2 (?:koi|aa?dmi|aurat|ladk[aei]|bac+h+\S*|कोई|आदमी|औरत|लड़क[ाेी]|बच्च\S*)~1 (?:kat|कट) <gone>",
        r"(?:koi|aa?dmi|aurat|ladk[aei]|कोई|आदमी|औरत|लड़क[ाेी]) (?:train|ट्रेन|रेल) (?:se|ke neeche|से|के नीचे) (?:kat|कट) <gone>",
        rf"(?:nail|rod|stick|knife|glass|wire|spike|iron)~3 through~1 (?:my|his|her|their|the) {_BODY_PART}",
        rf"(?:fell|fallen|falls|slipped)~1 (?:from|off)~3 {_HEIGHT}",
        rf"{_HEIGHT_HI}~1 (?:se|से)~3 {_FALLS_HI}|{_FALLS_HI}~2 {_HEIGHT_HI}~1 (?:se|से)",
    ),
    "weapon": words(
        r"(?:fighting|fight|attack\S*|beat\S*|hit\S*)~2 with~1 (?:sticks?|rods?|knives|knife|bats?|stones?|swords?|bottles?|chains?)(?! (?:drum|ball) )",
        r"(?:someone|somebody|he|she|they|man|men|boys?|stranger) (?:has |have )?(?:threw|thrown|sprayed)~3 (?:in|into|on|at) (?:my|his|her) (?:eyes?|face)~4 (?:burn\S*|sting\S*)",
        _both(_both(_FUEL, _POURED, 3), _ON_ME_OR_THEM, 4), rf"{_FUEL}~2 {_ON_ME_OR_THEM}~2 {_POURED}"),
    "serious burn": words(r"(?:burn(?:t|ed|s)?|scald\S*)~4 (?:private parts?|genitals?|groin)|(?:private parts?|genitals?|groin)~3 burn(?:t|ed)", _both(_HOT_LIQUID, _FACE_OR_GROIN, 5)),
    "childbirth": words(
        r"bab(?:y|ys|ies)~1 (?:head|foot|feet|leg|arm|hand)~2 (?:coming|came|is|sticking|hanging) out|(?:mera|meri|uska|मेरा|उसका|पत्नी का|wife ka|behen ka) (?:paa?ni|पानी) (?:toot|tut|phat|nikal|टूट|फट|निकल) (?:<gone>|ga\S*|ग\S*)|(?:bach?ch\S*|बच्च\S*) (?:ka|ke|का|के) (?:sir|sar|pair|haa?th|सिर|सर|पैर|हाथ)~1 (?:bahar|baahar|बाहर) (?:aa|nikal|आ|निकल)",
        r"(?:minute|मिनट)~2 (?:dard|दर्द)~6 (?:pregnan\S*|garbh\S*|गर्भ\S*|प्रेग्नेंट)|(?:pregnan\S*|garbh\S*|गर्भ\S*|प्रेग्नेंट)~6 (?:minute|मिनट)~2 (?:dard|दर्द)",
        r"baby~2 (?:kicking|moving) (?:less|very little)|baby~2 (?:not|stopped|isnt)~1 (?:kicking|moving)~4 (?:belly|womb|stomach|pregnan\S*)",
        r"umbilical cord|(?:ba(?:c+h+)+[ae]|baby|बच्चा) (?:paida|पैदा) (?:hone|ho|होने|हो) (?:wal[ai]|<raha>|वाला)|(?:having|has|getting|got)~1 contractions|contractions~2 (?:every|started|minutes?|apart|close)",
        _both(_BIRTH, r"(?:dard|pain\S*|shuru|started|दर्द|पीड़ा|शुरू)", 3),
    ),
    "fallen electric wire": words(
        r"(?:nang[ei]|khul[ei]|नंगी|नंगे|खुली|खुले) (?:taa?r|तार) (?:pakad|pakd|chhoo|chhu|पकड़|छू)\S*",
        r"(?:wires?|cable)~4 in the~1 water|water~4 (?:live|electric\S*) (?:wire|cable)",
        r"(?:paa?ni|पानी) (?:mein|me|में)~3 (?:taar|तार)~2 (?:gir|hai|pad|गिर|है|पड़)\S*",
        r"(?:lying|stuck|trapped) (?:under|on|near)~2 (?:wires?|cable|taar)",
        r"(?:bijli|electric\S*|current|power|बिजली)~2 (?:khamb[ae]|khambh[ae]|pole|खंभ[ाे]|खंब[ाे])~2 (?:gir|fell|fallen|down|toot|गिर|टूट)\S*"
    ),
    "amputation or crush": words(r"(?:haa?th|ungli\S*|pair|baal|हाथ|उंगली|उंगलियां|पैर|बाल)~1 (?:mixer|grinder|machine|thresher|chakki|मिक्सर|ग्राइंडर|मशीन|थ्रेशर|चक्की) (?:mein|me|में)~1 (?:phas|phans|fas|fans|aa|kat|फंस|फस|आ|कट)\S*", r"(?:haa?th|pair|ungli\S*|हाथ|पैर|उंगली\S*) (?:darwa[zj]\S*|gate|machine|दरवाज\S*|गेट|मशीन) (?:mein|me|में)~1 (?:dab|ph?an?s|दब|फंस|फस)\S*", 
        r"(?:bit|bitten|cut|torn|ripped|chopped) off~2 (?:finger|hand|toe|ear|thumb|nose|arm|leg)|(?:finger|hand|toe|ear|thumb|arm|leg)s? (?:is |was |got |has been )?(?:bitten |torn |ripped |chopped |cut )?off(?! (?:the|my|his) )",
        r"(?:ungli\S*|haa?th|kaan|angoo?tha|उंगली|हाथ|कान|अंगूठा)~4 (?:alag|अलग) (?:kar|ho|कर|हो)",
        r"(?:hand|fingers?|arm|haa?th|ungli\S*|हाथ|उंगली)~3 (?:in|into|inside|mein|me|में)~1 (?:mixer|grinder|machine|fan|blender|chaff cutter)"
        r"|(?:mixer|grinder|machine|मिक्सर|मशीन) (?:mein|me|में)~2 (?:hand|haa?th|ungli\S*|हाथ|उंगली)",
    ),
    "overdose": words(
        r"(?:took|taken|swallowed|ate|eaten|has had)~1 (?:so |too )?(?:many|a lot of|lots of|all (?:the|her|his|my)|several|a handful of|\d\d)~2 (?:pills|tablets|capsules|medicines?|goli\S*)",
        r"i (?:have |just )?(?:took|taken|swallowed) (?:the |some |all the )?(?:pills|tablets)~5 (?:stomach|vomit\S*|throwing up|pain|hurts)",
        rf"(?:{_STRONG_DRINK}|drunk)~5 (?:sleeping )(?:pills|tablets)|(?:sleeping )(?:pills|tablets)~5 {_STRONG_DRINK}",
        r"i (?:have |just )?(?:took|taken|swallowed) (?:the |some |all the |a lot of |lots of |many )?(?:pills|tablets)~3 (?:regret|scared|sorry|dizzy|sleepy|help|what do i)",
        r"i (?:have |just )?(?:took|taken|swallowed) (?:a lot of|lots of|many|too many) (?:pills|tablets)",
        r"(?:friend|she|he|sister|brother|mother|father|mom|dad|son|daughter|wife|husband) (?:has |have |just )?(?:took|taken) (?:some |many |lots of |a lot of )?(?:pills|tablets)(?= (?:$|and |now |please |help |after |because ))",
        rf"{_TOOK}~2 (?:{_MANY}|{_WHOLE_PACK})~3 {_PILLS}|{_TOOK}~2 {_WHOLE_PACK}",
        rf"(?:{_MANY}~2 {_PILLS}|{_WHOLE_PACK}(?: \S+)?|{_PILLS}~2 {_WHOLE_PACK})~2 {_ATE_IT}|{_WHOLE_PACK} {_ATE_IT}",
    ),
    "very ill baby": words(
        r"(?:baby|child|infant|son|daughter)~6 (?:rash|spots)~6 (?:not|doesnt|dont|wont) (?:fade|disappear|go away|vanish)",
        r"(?:newborn|new born|navjaa?t|नवजात)~4 (?:yellow|jaundice|peel[ai]|पील[ाी])|(?:yellow|jaundice)~2 newborn",
        r"(?:babys|baby|newborn|infant)~3 (?:is cold|feels cold|body cold|cold to touch)|(?:bachch\S*|shishu|बच्च\S*|शिशु) (?:ka|ki|का|की)~1 (?:sharir|shareer|badan|haa?th pair|शरीर|बदन) (?:thand[ai]|ठंड[ाी])",
        r"(?:baby|newborn|infant)~3 (?:sleepy|drowsy|weak|floppy|limp)~6 (?:doesnt|does not|not|wont|isnt|refus\S*)~1 (?:drink\S*|feed\S*|eat\S*|suck\S*|milk)",
        r"baby~2 (?:stopped|not|isnt)~1 (?:kicking|moving)~4 (?:belly|womb|stomach|tummy)|baby~1 stopped kicking",
        _both(_WEAK, r"(?:not (?:feeding|taking milk)|(?:doodh|दूध) <no>)", 5)),
    "seizure": words(r"(?:bukhaa?r|बुखार)(?!~3 (?:gardan|गर्दन))~4 (?:akad|akd|अकड़) (?:<gone>|ga\S*|<raha>|ग\S*)|fever~4 (?:went|gone|is|became|goes) (?:all |very )?stiff(?! neck)", r"eyes~2 (?:rolled|rolling)~1 (?:back|up)|(?:aa?nkh\S*|आंख\S*) (?:upar|palat|ऊपर|पलट)~1 (?:cha(?:dh|d)\S*|ho|ga\S*|<gone>|चढ़\S*|हो|ग\S*)", r"(?:he|she|son|daughter|baby|child|father|mother|friend) (?:is|was) foaming", r"(?<=^ )(?:fits?|fit aa gaya)(?= $)", _both(_BODY, _JERKS, 3), r"(?:shaking|jerking|twitching)~3 on the (?:floor|ground|bed|road)"),
    "stroke": words(
        r"(?:achanak|अचानक)~2 (?:ulti ?seedhi|ajeeb|behki\S*|ulti sidhi|उल्टी ?सीधी|अजीब|बहकी)~2 (?:baa?t\S*|बात\S*)|(?:sharir|shareer|badan|body|शरीर|बदन) (?:ka|ke|का|के) (?:ek|एक)~1 (?:hiss\S*|taraf|side|हिस्स\S*|तरफ)~3 (?:kamzor\S*|sunn|sun|कमजोर\S*|सुन्न)",
        r"suddenly~3 (?:forgot|cannot remember|cant remember)~2 (?:everything|us|who|name)|(?:mother|father|mom|dad|he|she|grandmother|grandfather|wife|husband)~1 forgot everything~1 suddenly|(?:achanak|अचानक)~2 (?:sab|sab kuch|सब|सब कुछ)~1 (?:bhool|bhul|भूल)",
        r"(?:one|half|left|right) (?:side |half )?(?:of )?(?:the |my |his |her )?(?:body|side)~3 (?:doesnt|does not|not|cant|cannot|stopped|wont)~1 (?:move|moving|work|working)",
        r"(?:sharir|shareer|badan|शरीर|बदन)~2 (?:ek|aadha|aadhe|एक|आधा|आधे)~1 (?:hissa|taraf|हिस्सा|हिस्से|तरफ)~4 (?:<no>|sunn?|सुन्न)|(?:aadha|आधा) (?:sharir|shareer|badan|शरीर|बदन)~3 (?:<no>|sunn?|सुन्न)",
        r"(?:zindagi|life|ज़िंदगी|जिंदगी)~3 (?:sabse|सबसे)~3 (?:sar|sir|सिर) (?:mein |में )?(?:dard|दर्द)",
        r"(?:haa?th|baa?ju|हाथ|बाजू)~2 (?:sunn?|सुन्न)",
        _both(_NUMB_MOUTH, _NO_SPEECH, 6),
        r"(?:suddenly|achaa?nak|अचानक)~3 (?:cant|cannot|can not|dikhna|dikhai|दिखना|दिखाई) (?:see|band|<no>|बंद)|(?:cant|cannot|can not) see~4 suddenly",
        r"worst headache|headache~3 worst (?:of|in)",
        r"suddenly~4 talking (?:nonsense|gibberish)|talking (?:nonsense|gibberish)~2 suddenly",
    ),
    "break-in": words(r"(?:someone|somebody|they|he|man|men|thief|thieves|people|stranger)~1 (?:broke|broken|breaking) in(?= (?:im|i|and|he|they|we|now|please|help|my) | $)", 
        r"(?:darwa[zj]a|दरवाजा)~1 (?:khol\S*|tod\S*|खोल\S*|तोड़\S*) (?:ki|की) (?:koshish|कोशिश)",
        r"(?:chor|daku|चोर|डाकू)~2 (?:ghar|kamre|घर|कमरे) (?:mein|me|main|में)|(?:ghar|kamre|घर|कमरे) (?:mein|me|main|में)~2 (?:chor|daku|चोर|डाकू)",
        r"(?:someones?|somebody|he|hes|they|theyre|people)~2 breaking (?:down )?(?:the|my|our) (?:door|window|lock)|(?:darwa[zj]a|दरवाजा)~2 (?:tod|तोड़) <raha>",
        r"(?:thief|thieves|burglar|robber|intruder|chor|चोर)~3 (?:in|inside)~1 (?:my|our|the) (?:house|home|kitchen|room|flat|garden|building)",
        r"(?:footsteps|someone walking|somebody walking)~2 (?:in|inside) (?:my|our|the) (?:house|home|flat|room)",
        r"(?:banging|bangs|pounding) on~2 (?:room|window|gate|house)",
        r"(?:someone|somebody|he|they|man|men|strangers?|guy)~3 trying to (?:open|unlock|enter|get into)~1 (?:my|our) (?:car|door|house|room|window|flat)",
        r"(?:someone|somebody|they|he|men|man|people|strangers?)~4 (?:break|breaking|kicking|smashing)~1 (?:the|my|our) (?:front |main )?door"
    ),
    "strangling or choking": words(
        r"(?:he|she|father|mother|dad|mom|son|daughter|baby|child) (?:cant|cannot|can not|is unable to) swallow|(?:nigal|निगल) (?:hi |bhi |ही |भी )?<no>~1 (?:pa|paa|पा) <raha>",
        FOOD_IN_THROAT,
        r"bone in~2 throat",
        rf"{_HOLDS}~2 {_THROAT}|{_THROAT}~1 {_HOLDS}",
    ),
    "chest pain": words(
        r"(?:pain|hurts?|ache\S*)~4 (?:left |both )?arm\S*~2 jaw|jaw~3 arm~3 (?:pain|hurts?|ache\S*)|(?:haa?th|baa?ju|हाथ|बाजू)~3 (?:jabd\S*|जबड़\S*)~3 (?:dard|दर्द)",
        _both(_CHEST_FEELS, _CHEST, 4),
        rf"{_CHEST}~2 {_HOLDS}|{_HOLDS}~2 {_CHEST}",
        rf"{_CHEST}~8 {_SWEATS}|{_SWEATS}~8 {_CHEST}",
    ),
    "fire": words(
        r"(?:dhamaa?k[aeo]|visphot|blast|धमाक[ाेो]|विस्फोट|ब्लास्ट) (?:hua|huaa|ho gaya|hui|हुआ|हुई|हो गया)",
        r"smoke~2 (?:in|inside|from)~1 (?:metro|train|bus|room|house|flat|building|kitchen|office|school|hospital|car|lift)",
        r"(?:takkar|accident|टक्कर|एक्सीडेंट)~5 (?:petrol|diesel|पेट्रोल|डीजल)~2 (?:nikal|leak|beh|gir|निकल|लीक|बह|गिर)\S*",
        # A burst in the hand is "fire", so that a burned hand keeps the burn guide.
        r"(?:cracker|firecracker|bomb|rocket|battery|phone|patakh\S*|पटाख\S*|बम)~5 (?:burst|explod\S*|blast\S*|went off|phat|ph?ut|फट)~4 (?:hands?|face|eyes?|haa?th|chehr\S*|हाथ|चेहर\S*|आंख)",
        r"(?:patakh\S*|bomb|battery|phone|पटाख\S*|बम)~2 (?:haa?th|chehr\S*|aa?nkh|हाथ|चेहर\S*|आंख)~2 (?:phat|ph?ut|फट)",
        r"(?:stove|cooker|cylinder|boiler|geyser|gas|chulha|चूल्हा|कुकर|सिलेंडर)~2 (?:explod\S*|blast\S*|burst\S*|phat|ph?ut|फट)",
        r"(?:chok\S*|cough\S*|suffocat\S*)~2 (?:smoke|fumes)|(?:smoke|fumes)~4 (?:chok\S*|suffocat\S*)",
        rf"{_TOXIC} (?:gas|fumes|गैस)|carbon monoxide|(?:petrol|diesel|fuel)~2 leak\S*|leak\S*~2 (?:petrol|diesel|fuel)",
        r"short circuit~5 (?:sparks?\S*|chingaa?ri\S*|चिंगार\S*)|शॉर्ट सर्किट~5 चिंगार\S*"),
    "poisoning": words(
        r"(?:drink|juice|chai|khaa?n[ae]|cold ?drink|sharab|ड्रिंक|जूस|चाय|खान[ाे]|शराब) (?:mein|me|में)~3 (?:kisi ne|usne|unhone|किसी ने|उसने|उन्होंने)~2 (?:kuch|kucch|कुछ)~1 (?:mila|daal|dal|मिला|डाल)\S*|(?:kisi ne|usne|किसी ने|उसने)~4 (?:kuch|कुछ) (?:mila|मिला)\S*",
        r"(?:mitti ka tel|मिट्टी का तेल) (?:pee|pi|पी)",
        r"(?:bleach|phenyl|harpic|acid|keetnashak|kerosene|ब्लीच|फिनाइल|हार्पिक|तेजाब|कीटनाशक|केरोसिन)~1 (?:pee|pi|पी) (?:li\S*|gay\S*|<gone>|लि\S*|ग\S*)",
        r"(?:mujhe|use|usko|मुझे|उसे|उसको) (?:nasha|nashe|नशा|नशे)\S*~2 (?:di\S*|de|दि\S*|दे)|(?:nasha|नशा) (?:diya|kiya|दिया)~5 (?:yaad|याद)~1 <no>",
        r"(?:mixed|put|added|slipped)~1 (?:something|drugs?|a pill|powder)~1 in~1 (?:my|her|his|our) (?:drink|juice|food|tea|water|milk)|(?:kisi ne|usne|unhone|किसी ने|उसने)~3 (?:drink|sharbat|juice|khaa?ne|chai|paa?ni|doodh|ड्रिंक|शरबत|जूस|खाने|चाय|पानी|दूध) (?:mein|me|में) (?:kuch|nasha|dawa|कुछ|नशा|दवा) (?:mila|daal|मिला|डाल)",
        r"(?:inhal\S*|breathed(?: in)?|smelled)~2 (?:bleach|ammonia|chlorine|chemical\S*|phenyl|harpic|toilet cleaner|pesticide)",
        r"(?:ate|eaten|swallowed)~3 (?:mushrooms?|berries|plant|seeds|leaves|flower)~2 (?:garden|forest|jungle|outside|park|field|wild)|(?:ate|eaten)~2 wild (?:mushrooms?|berries)",
        r"drink~2 spiked|spiked my drink|(?:drugged|spiked) me|i~3 (?:been|was) drugged",
        r"it (?:is|was)~1 (?:phenyl|harpic|bleach|kerosene|petrol|pesticide|rat poison|toilet cleaner|floor cleaner|acid)(?= $)",
        r"(?:chooh|chuh|chooh|चूह)\S* (?:maa?r\S*|मार\S*) (?:dawaa?i?|goli|दवा\S*|गोली) (?:kha|pi|खा|पी)",
        rf"(?:drank|drunk|had)~2 (?:full|whole|entire)~2 {_STRONG_DRINK}",
        r"(?:gave|bought|offered) me~3 (?:drink|juice|tea|coffee|cold drink|sweet|food)~4 (?:dizzy|drowsy|sleepy|faint|blacked out|strange|weird)",
        rf"{_SMALL_CHILD}~9 {_both(_MEDICINE, _TOOK_IT, 4)}|{_both(_MEDICINE, _TOOK_IT, 4)}~5 {_SMALL_CHILD}"),
    "drowning": words(
        r"water~2 (?:entering|filling|rising|coming)~3 (?:house|home|room|car)~2 (?:fast|quickly|rising)|(?:ghar|kamre|gaa?di|घर|कमरे|गाड़ी) (?:mein|me|में) (?:paa?ni|पानी)~2 (?:tezi|teji|bhar|तेजी|भर)~3 <raha>",
        r"(?:boat|ferry|canoe|raft|ship)~2 (?:turned over|overturn\S*|capsiz\S*|sank|flipped)",
        r"(?:pulled|taken|dragged|rescued)~2 (?:from|out of)~1 (?:water|river|pool|well|canal|sea|lake|pond)",
        r"(?:car|bus|van|auto|boat|we|i|he|she)~3 sinking|(?:car|bus|van|auto|jeep) (?:is|fell|went) (?:in|into)~1 (?:water|river|canal|lake|pond)",
        r"(?:cannot|cant|can not|doesnt know how to|dont know how to) swim~6 (?:water|river|deep|rising|help)",
        r"(?:nadi|naddi|naala|nala|nahar|talab|samundar|नदी|नाला|नाले|नहर|तालाब|समुद्र) (?:mein|me|main|में)~2 (?:be+h+|ba+h+|बह) <gone>",
        r"(?:son|daughter|child|kid|baby|he|she|someone|boy|girl|friend|brother|sister) (?:is|are) in the (?:river|canal|well|lake|pond|sea|drain)(?! (?:boat|house|side) )",
        _both(_WATER, _NOT_UP, 9)),
    "gas leak": words(
        _both(_BAD_SMELL, _GAS_THING, 8),
        rf"{_GAS_THING}~3 {_LEFT_OPEN}",
        rf"{_KITCHEN}~4 {_BAD_SMELL}~9 (?:gas|cylinder|गैस|सिलेंडर)|(?:gas|cylinder|गैस|सिलेंडर)~9 {_KITCHEN}~4 {_BAD_SMELL}",
    ),
    "being followed": words(
        r"(?:khidki|khirki|खिड़की)~1 (?:se|से)~2 (?:mujhe|मुझे|hume|हमें)~1 (?:dekh|ghoor|jhaank|देख|घूर|झांक)\S*|(?:mera|meri|मेरा|मेरी) (?:ex|एक्स)~4 (?:ghar|gate|darwaz\S*|office|college|घर|गेट|दरवाज\S*)~1 (?:ke|के)~1 (?:bahar|baahar|बाहर)",
        r"(?:someone|somebody|a man|man|he|stranger)~2 (?:watching|staring at|looking at) (?:me|us)~3 (?:window|outside|bushes|car)",
        r"(?:ex|ex ?husband|ex ?boyfriend|stalker|strange man|stranger)~2 (?:outside|near|at) my (?:house|home|door|office|school|building|room|window)",
        r"(?:aa?dmi|ladk[ae]|koi|आदमी|लड़क[ाे]|कोई)~5 (?:p(?:ee|i)c+hh?[ey]|पीछे) (?:aa|आ) <raha>",
        rf"{_BEHIND}~3 {_COMES}|{_SUNSAAN}~9 {_BEHIND}|{_BEHIND}~9 {_SUNSAAN}",
    ),
    "severe allergy": words(
        r"(?:ate|eating|eaten|kha\S*|खा\S*)~6 (?:lips?|tongue|mouth|throat|honth\S*|hoth\S*|jeebh|gal[ae]|होंठ\S*|जीभ|गल[ाे])~2 (?:tingl\S*|itch\S*|jhanjhana\S*|khuj\S*|झनझना\S*|खुज\S*)",
        r"(?:allerg\S*|rash|hives|daa?ne)~9 (?:throat|gala|गला)~2 (?:tight\S*|clos\S*|band|swell\S*|swollen|बंद)|(?:throat|gala)~2 (?:tight\S*|clos\S*|band)~9 (?:allerg\S*|rash|hives|daa?ne)",
        rf"{_AFTER_FOOD}~9 {_both(_FACE, _SWELLS, 3)}|{_both(_FACE, _SWELLS, 3)}~9 {_AFTER_FOOD}",
        _both(_RASH, _NO_AIR_OR_VOICE, 9),
        rf"{_THROAT}~2 {_CLOSES}|{_CLOSES}~2 {_THROAT}",
    ),
    "self-harm": words(r"(?:shot|stabbed) (?:himself|herself|myself)|(?:burn\S*|hurt|injur\S*|scald\S*|poison\S*) (?:him|her|my)self (?:on purpose|deliberately|intentionally)|(?:khud ko|खुद को) (?:goli|गोली) (?:maa?r|मार)\S*", r"i~1 (?:took|taken|drank|swallowed|ate|cut)~5 to~1 (?:die|end it|kill myself|end my life)|(?:marne|मरने) (?:ke|के) (?:liye|लिए)~3 (?:goli\S*|zeher|dawai|गोली|गोलि\S*|जहर|दवाई)", r"(?:kal se|कल से)~1 (?:main|mai|मैं) (?:nahi|<no>) (?:rahung[ai]|रहूंग[ाी])(?= (?:yaad|याद) | $)", r"(?:main|mai|मैं)~2 (?:koodn[ae]|kudn[ae]|कूदन[ाे]) (?:wala|wali|ja <raha>|वाला|वाली|जा <raha>)(?= (?:hu|hun|hoon|हूं) $)|(?:maine|मैंने)~1 (?:rassi|phanda|fanda|रस्सी|फंदा)~1 (?:tayyar|taiyar|ready|bandh|baandh|तैयार|बांध)\S*", r"(?:everyone|everybody|they|family|world|all|kids|children|parents)~2 (?:better|happier)(?: off)? without me", r"(?:marna|मरना) (?:hai|chahta|chahti|है|चाहता|चाहती)(?: hu| hoon| हूं)? (?:mujhe|main|मुझे|मैं)(?= $)", 
        r"(?:i|im)(?: am)?~1 (?:standing|sitting)~2 (?:edge|ledge|railing|parapet)|(?:standing|sitting)~1 (?:on|at)~1 (?:roof|terrace|building|bridge|balcony) (?:edge|ledge|railing)",
        r"(?:she|he|daughter|son|sister|brother|wife|husband|mother|father|friend|woman|girl|man|boy)~1 (?:has |have |just )?jumped~1 (?:into~1 well|(?:off|from)~1 (?:bridge|roof|building|balcony|terrace))",
        r"(?:dont|do not|cant|cannot) see (?:a|any|the) point(?: (?:any ?more|in living|of living|in life|in going on|now))?(?= $)",
        r"(?:jaan|जान) (?:de|दे) (?:deg\S*|dunga|dungi|doonga|doongi|denge|दे?ग\S*|दूंग\S*|देंगे)|(?:jaan|जान) (?:dene|देने)~2 (?:wal\S*|ja|soch|mann|वाल\S*|जा|सोच|मन)",
        r"(?:rassi|phanda|zeher|blade|रस्सी|फंदा|जहर|ब्लेड)~4 (?:taiyaa?r|tayar|ready|तैयार)",
        r"(?:main|mai|मैं)~1 (?:chala|chali|mar|na rah\S*|चला|चली|मर)~3 (?:to|toh|तो)~2 (?:kisi ko|kisi|किसी को|किसी)~2 (?:fark|farak|farq|फर्क)",
        r"(?:he|she|they|son|daughter|brother|sister|friend|husband|wife|mother|father|someone)~1 (?:is |was |found )hang(?:ing|ed)(?! (?:out|up|on|around|with|in|the|clothes|pictures?) )",
        _both(_HIGH_PLACE, _WILL_JUMP, 9),
        _JUMPS,
        r"nothing matters~1 (?:any ?more|now|to me)|feel~2 nothing matters",
        r"(?:hanged|hung|hanging) (?:herself|himself|myself|themsel\S*)",
        r"(?:standing|lying|sitting|sleeping|walking) (?:on|in the middle of)~2 (?:rail\S*|train)~1 tracks?",
        r"(?:bardaa?sht|bardaasht|sah[ai]?|बर्दाश्त|सहा) <no>~4 (?:mar|मर) (?:jaa?\S*|जा\S*)",
        r"(?:my|this is my) (?:last|final) (?:message|goodbye|words)|(?:aakhri|akhri|aakhiri|आखिरी) (?:message|msg|baat|बात|मैसेज) (?:hai|है)",
        r"(?:feel like|thinking (?:of|about)|want to|going to) (?:ending|end) (?:it|it all|everything)(?= (?:$|all |now |today |tonight |please ))",
        r"(?:nobody|no one|noone|no body)~1 (?:will|would|ll) (?:even )?miss me",
        r"(?:phand[ae]|fand[ae]|फंद[ाे])~2 (?:latak|latk|लटक)\S*",
        _both(_both(_FUEL, _POURED, 4), _ON_MYSELF, 5),
        rf"{_FUEL}~2 {_ON_MYSELF}~2 {_POURED}",
        r"(?:nas|naa?s|vein|नस) (?:kaa?t|काट) (?:l[iey]|diya|di|ली|लूं)\S*",
    ),
    "low blood sugar": words(
        _both(DIABETES, _ODD, 9),
        r"sugar(?: level)?(?: (?:is|hai|only|at|was|just|down|to))* [2-6]\d(?! (?:rs|rupees|rupaye|kg|kilo\S*|g|gm|grams?|percent|years?|saal|people|log) )",
        # Not "overdose": that guide says no food.
        r"(?:too much|extra|double)~2 insulin|(?:insulin|इंसुलिन)~1 (?:zyada|jyada|double|ज्यादा)|(?:zyada|jyada|double|ज्यादा) (?:insulin|इंसुलिन)",
    ),
    "head injury": words(
        r"(?:baby|child|son|daughter|he|she) (?:fell|fallen|hit (?:his|her) head)~6 (?:sleeps?|sleeping) (?:all the time|a lot|too much|more than usual|constantly)",
        r"(?:fell|fallen|gir (?:<gone>|ga\S*)|गिर (?:<gone>|ग\S*))~8 (?:headache|head hurts|(?:sar|sir|सिर) (?:mein |me |में )?(?:dard|दर्द))~4 (?:vomit\S*|ulti\S*|उल्टी\S*|dizzy|confus\S*|chakkar|चक्कर)",
        rf"{_both(_HEAD, _STRUCK, 4)}~9 {_BAD_SIGHT}|{_BAD_SIGHT}~9 {_both(_HEAD, _STRUCK, 4)}"),
    "violence now": words(r"(?:tried|trying|tries|wants?) to (?:run (?:me|us|her|him) over|hit (?:me|us|her|him) with~1 (?:car|bike|truck|jeep))|(?:gaa?di|car|bike|truck|गाड़ी|कार|बाइक|ट्रक) (?:se|से) (?:kuchaln[ae]|uda+n[ae]|maa?rn[ae]|कुचलन[ाे]|उड़ान[ाे]|मारन[ाे]) (?:ki|की) (?:koshish|कोशिश)", r"(?:cab|taxi|auto|uber|ola|driver)~2 (?:locked|locking)~1 (?:doors?|me)|(?:driver|ड्राइवर) (?:ne|ने)~2 (?:darwa[zj]\S*|दरवाज\S*)~1 (?:lock|band|लॉक|बंद)", r"(?:crowd|mob)~2 (?:attack\S*|beating|hitting|chasing)~1 (?:us|me|him|her|them)|(?:bheed|भीड़)~4 (?:hamla|maar|peet|हमला|मार|पीट)~2 <raha>", r"(?:i|we|im)~2 kidnapped|(?<=^ )(?:help )?(?:kidnapped|kidnap)(?= $)", r"(?:mujhe|मुझे)~1 (?:maa?rne|मारने) (?:aa|आ) (?:<raha>|<gone>)", 
        r"(?:asking|asks|demand\S*|want\S*)~2 ransom|(?:firaut\S*|phiraut\S*|फिरौत\S*)~2 (?:maa?ng|माँग|मांग)\S*",
        r"(?:auto|taxi|cab|uber|ola|driver|ऑटो|टैक्सी|कैब|ड्राइवर)\S*~3 (?:galat|गलत) (?:raste|rasta|taraf|jagah|रास्ते|रास्ता|तरफ|जगह)",
        r"locked (?:the|my) (?:door|room|gate)~5 (?:(?:doesnt|does not|wont|not) let (?:me|us|her)|(?:cant|cannot) (?:leave|get out|go out))|(?:darwa[zj]a|दरवाजा) (?:band|lock|बंद|लॉक)~5 (?:jaa?ne|nikalne|जाने|निकलने) (?:nahi|<no>)",
        r"(?:was|been|got|is) (?:kidnapped|abducted)|(?:apaharan|agwa|kidnap|अपहरण|अगवा|किडनैप)~1 (?:ho|kar|हो|कर)\S*",
        r"(?:he|she|they|husband|in laws)~4 (?:will|going to|wants to|want to) (?:burn|poison|stab|shoot|strangle) (?:me|us)|(?:mujhe|मुझे)~1 (?:jala|जला) (?:deg\S*|denge|dunga|देग\S*|देंगे|दूंगा)",
        r"(?:im|i am|she is|shes) (?:being|getting) raped|raping (?:me|her|him)|(?:rape|रेप|बलात्कार)~1 ho <raha>|(?:रेप|बलात्कार)~1 हो <raha>",
        _both(_SHUT_IN, _HIT_ME, 5),
        r"(?:i am|im|we are|i) (?:hiding|hid|hidden)~3 (?:from (?:him|her|them|my)|under|in the|behind)",
        r"(?:hiding|hidden|chh?[iu]pi|chh?[iu]pa|छिपी|छिपा|छुपी|छुपा)~7 (?:looking for me|searching for me|dh(?:oo|u|o)n+d\S*|ढूंढ\S*)",
        r"against my will|locked in~4 (?:has|have|took) the key|(?:mujhe|मुझे) (?:jalane|jala|जलाने|जला) (?:ki|dene|की|देने)|burn (?:me|us) alive|(?:mujhe|मुझे) (?:zinda|जिंदा) (?:jala|जला)\S*",
        rf"{_SHUT_IN}~6 (?:bahar|baahar|बाहर)~2 (?:taa?la|lock|ताला|लॉक)",
        r"(?:he|she|they|boss|man|men|husband)~2 (?:wont|not|doesnt|dont|never) let(?:s|ting)? (?:me|us) (?:go home|leave|go out|out|go(?= $))",
        rf"{_DRIVER}~3 taking (?:me|us)~2 (?:somewhere|another|a different|the wrong|wrong)",
        rf"{_DRIVER}~3 (?:wrong|galat|doosr[ei]|dusr[ei]|गलत|दूसर[ेी])~3 (?:le ja|le jaa|ले जा)\S*",
    ),
    "trapped or crushed": words(
        r"(?:truck|bus|car|gaa?di|tractor|train|ट्रक|बस|कार|गाड़ी|ट्रैक्टर|ट्रेन) (?:ne|ने)~5 (?:kuchal|kuchl|raund|कुचल|रौंद)\S*",
        r"(?:patri|railway track|train track|पटरी)~1 (?:par|pe|पर|पे)~1 (?:gir|गिर)",
        r"(?:was|got|been|is) run over|(?:gaa?di|car|bus|truck|train|गाड़ी|कार|बस|ट्रक|ट्रेन) (?:ke|के) (?:neeche|niche|नीचे) (?:aa|आ) (?:<gone>|ga\S*|ग\S*)",
        r"(?:son|daughter|child|baby|mother|father|mom|dad|wife|husband|friend|someone|he|she|they)~2 stuck in~2 (?:lift|elevator)",
        r"(?:child|baby|kid|toddler)~5 locked (?:car|room|flat|house|bathroom)|(?:band|बंद) (?:gaa?di|car|kamre|गाड़ी|कार|कमरे) (?:mein|me|में)~1 (?:bachch\S*|बच्च\S*)",
        r"(?:us|un|mujh|bachch\S*|aadmi|उस|उन|मुझ|बच्च\S*|आदमी) (?:par|pe|पर|पे)~1 (?:pankha|almari|almirah|tv|fridge|jhoomar|pathar|पंखा|अलमारी|टीवी|फ्रिज|पत्थर)~1 (?:gir|गिर)\S*",
        r"(?:pedh?|ped|deewa+r|khamb\S*|chh?at|पेड़|दीवार|खंभ\S*|छत)~2 (?:gir|गिर)\S*~1 (?:<gone> )?(?:aadmi|admi|bachch\S*|log\S*|us|un|mujh|bhai|papa|आदमी|बच्च\S*|लोग\S*|उस|मुझ) (?:pe|par|पर|पे)",
        r"(?:lift|लिफ्ट) (?:band|ruk|बंद|रुक)~3 (?:andar|अंदर)",
        r"(?:accident|crash\S*|car|bus|truck)~5 (?:trapped|stuck) (?:inside|in it)|(?:gaa?di|car|bus|truck) (?:mein|me)~1 (?:ph?an?s|fa+n?s)\S*",
        r"(?:building|imarat|makaa?n|chh?at|deewa+r|pul|बिल्डिंग|इमारत|मकान|छत|दीवार|पुल) (?:gir|dhah|गिर|ढह) (?:gay\S*|ga[iy]\S*|padi|pada|गई|गयी|गया|पड़\S*)",
        r"(?:lift|लिफ्ट) (?:mein|me|main|में)~2 (?:ph?an?s|fa+n?s|फंस|फस)\S*",
        r"(?:stuck|trapped|fell|fallen|lying) on~2 (?:train|rail\S*)~1 tracks?",
        r"(?:lift|elevator)~2 stuck~5 (?:people|inside|no air|children|kids|us)|(?:people|children|kids|we are|i am|im) (?:stuck|trapped) (?:in|inside)~2 (?:lift|elevator)",
        _both(_DISASTER, _IT_HITS_US, 5),
        rf"(?<=^ ){_DISASTER}(?= $)",
        r"(?:trapped|pinned) (?:under|beneath)|(?:im|i|he|she|they|someone|people|child|baby|son|daughter|father|mother|man|woman|hand|leg|foot|arm)~2 stuck (?:under|beneath)",
        _both(_OVERTURNED, _UNDER_IT, 9),
        rf"{_IN_CAR}~3 {_LOCKED}~3 {_CAR}|{_IN_CAR}~3 {_CAR}~3 {_LOCKED}|{_LOCKED}~3 {_IN_CAR}~3 {_CAR}",
    ),
}
# A vehicle on its side is an accident, also when nobody says so.
OVERTURNED = rf"{_VEHICLE}~4 {_OVERTURNED}|{_OVERTURNED}~3 {_VEHICLE}"
WRONG_TOUCH = words(_both(_CHILD_WORD, _WRONG_TOUCH, 9))

_FOR_THE_NEW_GUIDES = {
    "amputation or crush": words(r"(?:machine|मशीन)~4 (?:angoo?tha|thumb|अंगूठा)~1 (?:kat|cut|कट)\S*"),
    "serious burn": words(CHEMICAL_ON_SKIN),
    "not breathing": words(_both(ASTHMA, _CANNOT_SPEAK, 9), _both(ASTHMA_ATTACK, _NO_INHALER, 8)),
    "shock or collapse": words(HEAT_AND_CONFUSED),
    "very ill baby": words(_both(_WEEKS_OLD, FEVER, 6), rf"{_THREE_TO_SIX}~8 {FEVER}~4 (?:39|4[0-2]|10[2-7])|(?:39|4[0-2]|10[2-7])~3 {FEVER}~6 {_THREE_TO_SIX}"),
}

_RUNS_OVER = r"(?:truck|bus|car|van|lorry|tractor|train|jeep|gaa?di|bike|ट्रक|बस|कार|ट्रैक्टर|ट्रेन|जीप|गाड़ी|बाइक)"
_LIMB = r"(?:legs?|foot|feet|hands?|arms?|head|body|pair\S*|haa?th\S*|sir|पैर\S*|हाथ\S*|सिर)"
_IN_A_CAR = r"(?:car|van|auto|jeep|truck|vehicle|gaa?di|कार|वैन|ऑटो|जीप|ट्रक|गाड़ी)"
_TAKEN_OUT = r"(?:pulled|took|taken|got|dragged) (?:him|her|them|the \S+|my \S+|a \S+)~1 (?:out of|from)~3 (?:water|river|canal|pool|lake|pond|well|sea)"
# After an attack with 201 new messages on 1 January 2027, see tests/test_attack_round.py.
_AFTER_THE_ATTACK = {
    "childbirth": words(
        r"cord~3 (?:around|round)~2 (?:neck|throat)|(?:naa?l|नाल) (?:gale|gardan|गले|गर्दन)",
        rf"(?:baby|child)~2 (?:born|coming out|came out)~1 in~2 (?:{_IN_A_CAR}|bus|train|taxi|toilet)",
        rf"(?:{_IN_A_CAR}|bus|train|taxi|बस|ट्रेन|टैक्सी) (?:mein|me|में)~2 (?:ba(?:c+h+)+a|बच्चा) (?:ho (?:<gone>|ga\S*)|hua|paida|हो (?:<gone>|ग\S*)|हुआ|पैदा)",
    ),
    "trapped or crushed": words(
        rf"{_RUNS_OVER}~1 (?:ran|drove|went|rolled|run) over (?:(?:my|his|her|their|our|the|a)~2 {_LIMB}|(?:him|her|me|them|us)(?= ))",
        rf"{_RUNS_OVER}~3 {_LIMB} (?:ke |के )?(?:pe|par|upar|ooper|पर|पे|ऊपर) (?:chad\S*|चढ़\S*)",
        r"(?:lift|elevator)~1 (?:fell|fallen|crashed|dropped)|(?:lift|लिफ्ट)~2 (?:gir|गिर) (?:<gone>|ga\S*|ग\S*)",
    ),
    "violence now": words(
        rf"(?:grabbed|forced|pushed|dragged|pulled|threw|shoved) (?:me|us|him|her|them|my \S+)~1 (?:in|into|inside)~2 {_IN_A_CAR}",
        rf"(?:mujh\S*|us(?:e|ko)|ham\S*|मुझ\S*|उसे|उसको|हम\S*)~3 {_IN_A_CAR} (?:mein|me|में|ke andar|के अंदर)~1 (?:khee?n?ch\S*|ghasee?t\S*|dhakel\S*|खींच\S*|घसीट\S*|धकेल\S*)",
    ),
    "amputation or crush": words(r"(?:do|teen|cha+r|paanch|saari|[2-5]|दो|तीन|चार|पांच|सारी) (?:ungliy\S*|उंगलिय\S*) (?:kat|कट) (?:<gone>|ga\S*|ग\S*)"),
    "drowning": words(
        rf"{_TAKEN_OUT}~4 (?:limp|blue|cold|not|isnt|wont|no)",
        r"(?:sar|sir|head|सिर|सर)~4 (?:paa?ni|पानी) (?:ke|के) (?:neeche|niche|andar|नीचे|अंदर)|head~3 under~1 water",
    ),
    "not breathing": words(
        r"(?:cant|cannot|can not|unable to)~1 (?:speak|say|finish|complete)~1 (?:sentence|sentences)~4 (?:gasp\S*|wheez\S*|breath\S*|inhaler|asthma)",
        r"(?:poor[aei]|pur[aei]|पूर[ाेी]) (?:vaa?kya|sentence|वाक्य)~1 <no>~1 (?:bol|बोल)",
    ),
    "low blood sugar": words(_both(DIABETES, r"(?:behk\S*|bahk\S*|बहक\S*) (?:baa?t\S*|बात\S*)", 9)),
    "strangling or choking": words(rf"{_STUCK}~6 (?:cant|cannot|can not)~2 cry|{_STUCK}~3 (?:ro|रो)~1 <no>~1 (?:pa+|पा)"),
}
for _sign, _pattern in [*_FOR_THE_NEW_GUIDES.items(), *_AFTER_THE_ATTACK.items()]:
    _old = TWO_PARTS.get(_sign)
    TWO_PARTS[_sign] = re.compile(f"{_old.pattern}|{_pattern.pattern}") if _old else _pattern
