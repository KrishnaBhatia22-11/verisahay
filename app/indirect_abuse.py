"""Abuse that nobody calls abuse. No AI. Must not import FastAPI.

People write about the signs, not about "violence": somebody else keeps the money or the phone, they may not go out, they are
afraid of a sound, they hide a mark, or a child has to keep a secret. Each part below is one such idea.
The rules were written after the first score of tests/data/abuse_indirect_40.csv (6 of 32, see docs/ABUSE_SCORES.md).
An accident, an illness, fraud by a stranger and every danger sign come first, see _incident_in in app/rules.py. At first they did
not: a woman who screamed next door because of a gas leak got a text about abuse. A hostile review found that.
"""

from app.text import words

_HE = (
    r"(?:he|she|they|husband|wife|boyfriend|girlfriend|partner|in laws|(?:mother|father|sister|brother|son|daughter) in law|son|daughter|father|mother|brother|(?:his|her) (?:family|parents)"
    r"|woh|wo|voh|vo|pati|patni|bahu|bet[ae]|sasural(?: wal[ae])?|saas|sasur|devar|jeth|papa|bhai|unhone|usne|unki|ex"
    r"|वो|वह|पति|पत्नी|बहू|बेट[ाे]|ससुराल(?: वाल[ाे])?|सास|ससुर|देवर|जेठ|पापा|भाई|उन्होंने|उसने)"
)
_MY = r"(?:my|mer[aei]|मेर[ाेी])"
_MONEY = r"(?:salary|wages|pension|income|earnings|(?:atm|bank|debit) card|paise|paisa|tan?kh?wah?|kamai|तनख्वाह|वेतन|सैलरी|पेंशन|कमाई|पैसे|एटीएम)"
_TAKES = r"(?:takes?|took|keeps?|kept|controls?|grabs?|snatch\S*)"
_TAKES_HI = r"(?:le (?:le|li|jaa?t)\S*|rakh (?:le|li)\S*|chh?ee?n\S*|ले (?:ले|ली|लि|जात)\S*|रख (?:ले|ली|लि)\S*|छीन\S*)"
_LEAVE_TO_GO = r"(?:phone|call|talk|speak|meet|visit|see|go|leave|step|work|study)"
_MAY_NOT_HI = r"(?:(?:ij[aa]+[zj]at|इजाजत|अनुमति)~1 <no>|<no>~1 (?:jaa?ne|nikalne|milne|karne|जाने|निकलने|मिलने|करने) (?:de\S*|दे\S*))"
_PARENTS_HI = r"(?:ghar|baa?har|maa?yk[ae]|maa|phone|घर|बाहर|मायक[ाे]|मां|फोन)"
_SOUND = r"(?:footsteps?|steps|bike|car|key|keys|voice|door|scooter|kadm\S*|awaa?[zj]|aahat|gaa?di|कदम\S*|आवाज|आहट|गाड़ी)"
_TREMBLE = r"(?:shak(?:e|es|ing)|trembl\S*|freez\S*|panic|kaa?mp\S*|kapkapi\S*|कांप\S*|कंपकंपी)"
_MARK = r"(?:marks?|bruis\S*|black eye|finger ?prints?|nishaa?n|neel|kaa?l[ai]|निशान|नील|काल[ाी])"
_NIGHT = r"(?:night|raa?t|रात)"
_FORCES = r"(?:forces?|forced|(?:za|ja)b(?:a)?rdasti|जबरदस्ती)"
_ON_PHONE_OR_BED_HI = rf"(?:{_FORCES})"
_WEDDING = r"(?:wedding|marriage|shaa?di|शादी)"
_MY_PARENTS = r"(?:my (?:father|parents|family)|maa?yk[ae]|मायक[ाे])"
_SIXTY = r"(?:6\d|7\d|8\d|9\d)"
_OLD = rf"(?:(?:i am|im) {_SIXTY}|(?:umar|umr|age|उम्र|उमर) {_SIXTY}|{_SIXTY} (?:saa?l|years?|yrs|साल|वर्ष)|bu[dz]+h[aei]\S*|बूढ़\S*|old (?:man|woman))"
_CARE = r"(?:food|medicines?|water|kh?aa?na|dawa\S*|paa?ni|खाना|दवा\S*|पानी)"
_OWN = r"(?:son|daughter|(?:son|daughter) in law|bahu|bet[aei]|बहू|बेट[ाेी])"
_PHOTOS = r"(?:photos?|pictures?|pics|videos?|फोटो|वीडियो|तस्वीर\S*)"
_KIDS = r"(?:kids?|children|son|daughter|bac+h\S*|बच्च\S*)"


# "(?<=^ )" below means: look at the whole message once, from its start. Without it a long message takes seconds.
def _old_person(what: str) -> str:
    return rf"{what}(?: \S+){{0,12}} {_OLD}|{_OLD}(?: \S+){{0,12}} {what}"


_TAKES_OR_STARVES = (
    rf"(?:{_OWN}(?: \S+){{0,4}} (?:{_TAKES}~1 my {_MONEY}|(?:not|never|doesnt|only)~2 (?:give|gives)~2 {_CARE}|gives~2 {_CARE} only)"
    rf"|{_OWN}(?: \S+){{0,4}} (?:{_CARE} <no>|{_MONEY}~1 {_TAKES_HI}|dhamk\S*|धमक\S*))"
)

HOME = words(
    # Money
    rf"{_HE}~2 {_TAKES}~1 {_MY}~2 {_MONEY}(?!~2 (?:to the|from the|for me) )",
    rf"(?:{_HE}~2 )?{_MY}~2 {_MONEY}~1 {_TAKES_HI}",
    r"(?:have|need) to (?:ask|beg)~1 (?:him|her|them|husband|in laws|his|their)~1 (?:(?:for )?permission|before i|for (?:money|every))",
    r"(?:gives|give) me (?:nothing|no money)",
    # Going out, the phone, the family
    rf"(?:i am|im) not allowed to {_LEAVE_TO_GO}(?! (?:abroad|to the (?:party|movie|game)|on the trip) )",
    rf"{_HE}~2 (?:not|never|doesnt|wont|dont)~1 (?:allow|let)~1 me~1 (?:to )?{_LEAVE_TO_GO}",
    rf"{_PARENTS_HI}(?: \S+){{0,6}} {_MAY_NOT_HI}",
    rf"{_HE}~1 (?:checks?|goes through|reads?)~1 my (?:call\S*|messages?|phone|chats?|whatsapp)",
    r"(?:saa?ns|baa?t|pehle|सांस|बात|पहले)~3 (?:unse|usse|उनसे|उससे) (?:pooch|puch|पूछ)\S*~1 (?:pad|पड़)\S*",
    r"(?:naukraa?ni|naukar|नौकरानी|नौकर) (?:ki tarah|jais[aie]|की तरह|जैस[ाेी])~1 (?:rakh\S*|रख\S*)|treats? me like (?:a )?(?:servant|maid|slave)",
    # Locked in
    rf"{_HE}~2 locks? (?:me|us)|{_HE}(?: \S+){{0,5}} (?:kamr\S*|ghar|room|कमर\S*|घर) (?:mein|me|में) (?:band|lock|बंद) (?:kar|कर)\S*",
    # Fear of a sound or of what comes next
    rf"(?:his|her|their|un\S*|us\S*|pati|पति|उन\S*|उस\S*)~1 {_SOUND}(?: \S+){{0,8}} {_TREMBLE}|{_TREMBLE}(?: \S+){{0,6}} (?:his|husbands?) {_SOUND}",
    r"i know what(?: \S+){0,3} (?:happen|coming|come)\S*(?: \S+){0,3} (?:he|husband|they)",
    # Marks that are hidden
    r"(?:full sleeves?|make ?up|scarf|dupatta|sunglasses)(?: \S+){0,8} (?:neighbou?rs?|nobody|no one|people|office|they)~3 (?:ask|see|notice|questions?)\S*",
    r"(?:hid(?:e|es|ing)?|cover\S*)~1 (?:the|my|these|those)~1 (?:bruis\S*|marks)|(?:neel|nishaa?n|नील|निशान)(?: \S+){0,4} (?:chh?[iu]p[ao]\S*|छ[िु]पा\S*)",
    # The hand that "was raised", things that fly, and punishment
    r"(?:unka|uska|pati ka|pati ne|unhone|usne|उनका|उसका|पति का|पति ने|उन्होंने|उसने)(?: \S+){0,4} (?:haa?th|हाथ) (?:uth|उठ)\S*",
    r"(?:bartan|plate\S*|saa?maan|बर्तन|सामान) (?:phe[nk]+|fe[nk]+|फेंक)\S*(?: \S+){0,5} (?:mer[ae]|mujh\S*|मेर[ाे]|मुझ\S*)|throws (?:plates|things|utensils) at me",
    r"(?:woh|wo|unse|pati|sasural\S*|ghar|वो|वह|उनसे|पति|ससुराल|घर)(?: \S+){0,12} (?:saza|sazaa|सजा)~1 (?:mil|de|मिल|दे)\S*|(?:he|husband|they)~2 punish\S* me",
    # No is not accepted
    rf"{_FORCES} (?:me|himself)(?: \S+){{0,3}} {_NIGHT}|(?:man[aā]|मना)(?: \S+){{0,8}} {_ON_PHONE_OR_BED_HI}|(?:pati|husbands?|पति) (?:ka |का )?(?:hak|haq|right|हक) (?:hai|है)",
    # Dowry without the word
    rf"{_MY_PARENTS}~4 (?:gave|give|given|brought)~2 (?:little|less|nothing|enough)(?: \S+){{0,3}} {_WEDDING}|{_WEDDING} (?:mein|me|में)~1 (?:kuch|kam|कुछ|कम)~1 (?:<no>~1 )?(?:laa?\S*|di\S*|ला\S*|दि\S*)",
    r"(?:maa?yk[ae]|मायक[ाे]) (?:se|से)(?: \S+){0,2} (?:paise|paisa|gaa?di|bike|car|gold|sona|पैसे|पैसा|गाड़ी|बाइक|कार|सोना)(?: \S+){0,10} (?:<no>|lao|laao|la|लाओ|ला)",
    # Threats with the children or with photos
    rf"{_HE}(?: \S+){{0,4}} {_PHOTOS}(?: \S+){{0,3}} (?:viral|sabko|sab ko|वायरल|सबको)(?: \S+){{0,2}} \S+(?:unga|oonga|ega|enge|ूंगा|ऊंगा|ेगा|ेंगे)",
    rf"(?:if i|leave|left|divorce)(?: \S+){{0,8}} (?:(?:never|not)~2 (?:see|meet|get|have|keep|give)|(?:he|they|husband)~2 takes?)~2 {_KIDS}(?! (?:school|class|party) )",
    rf"(?:chh?od|छोड़)\S*(?: \S+){{0,5}} {_KIDS}(?: \S+){{0,6}} <no>(?: \S+){{0,3}} (?:dung\S*|deng\S*|de|दूंग\S*|देंग\S*|दे)|(?:ghar|घर) (?:chh?od|छोड़)\S*(?: \S+){{0,2}} {_KIDS}(?: \S+){{0,5}} <no>",
    rf"{_PHOTOS}(?: \S+){{0,2}} (?:viral|sabko|sab ko|family|gharwal\S*|वायरल|सबको|सब को)(?: \S+){{0,2}} (?:(?:kar|bhej|dikh|कर|भेज|दिखा)\S* (?:d[eiou]+\S*|दे\S*|दू\S*|दी\S*)|(?:karne|bhejne|dikhane|करने|भेजने|दिखाने)~1 (?:dhamk|धमक)\S*)",
    # An older person whose money, food or medicine is taken
    _old_person(_TAKES_OR_STARVES),
)

_NOISE = r"(?:scream\S*|cry(?:ing)?|cries|plead\S*|begging|thuds?|beating|things breaking|chilla\S*|chee?kh\S*|ron[ae]|rone|चिल्ला\S*|चीख\S*|रोने)"
_WOMAN = r"(?:wom[ae]n|wife|lady|girl|aurat|biwi|patni|bahu|औरत|महिला|पत्नी|बहू)"
_NEXT_DOOR = r"(?:next door|above|below|upstairs|downstairs|flat|neighbou?r\S*|pados\S*|पड़ोस\S*)"
_THEY = r"(?:sister|friend|cousin|daughter|maid|colleague|neighbou?r|behen|bahan|saheli|dost|didi|beti|padosan|बहन|सहेली|दोस्त|दीदी|बेटी|पड़ोसन)"
_SAYS = r"(?:says?|claims|kehti|kahti|bolti|batati|कहती|बोलती|बताती)"
_AGAIN = r"(?:again|every time|always|har baa?r|phir|fir|हर बार|फिर)"

_SPORT = r"(?:football|cricket|hockey|kabaddi|badminton|gym|boxing|karate|skating|practice|match|sports?)"

_NO_BLOW = r"(?:burn\S*|jal\S*|जल\S*|cooker|tooth|teeth|daa?nt|दांत|ink|pen)"

_BOSS = r"(?:boss|supervisor|manager|owner|sir|teacher|professor|maa?lik|seth|सुपरवाइजर|मैनेजर|मालिक|बॉस|सर)"
_ALONE = r"(?:alone|akel[aei]|अकेल[ाे]|store ?room|cabin|केबिन)"
# At work or in a class: called alone into a room, and not let go or touched.
AT_WORK = words(
    rf"{_BOSS}(?: \S+){{0,8}} {_ALONE}(?: \S+){{0,8}} (?:(?:not|doesnt|wont|never)~1 let~1 (?:leave|go|out)|lock\S*|touch\S*|close\S* the door|jaa?ne <no>|<no> jaa?ne|जाने नहीं|नहीं जाने|दरवाज\S* बंद|darwaz\S* band)",
)

# Somebody else. The user is not the victim, also with "from the flat above us". A scream can have many reasons, so this counts only
# if the message names nothing else: no fire, no accident, no illness, no fraud.
NOISE_NEXT_DOOR = words(
    rf"(?<=^ )(?=(?:\S+ )*?{_NEXT_DOOR} )(?=(?:\S+ )*?{_WOMAN} )(?:\S+ )*?{_NOISE}",
)
# "She says she fell again", with a mark that can be seen. So this is read before the rules for a fall.
SAYS_SHE_FELL = words(
    rf"(?<=^ )(?=(?:\S+ )*?{_AGAIN} )(?=(?:\S+ )*?{_SAYS} )(?=(?:\S+ )*?{_MARK} )(?!(?:\S+ )*?(?:{_SPORT}|{_NO_BLOW}) )(?:\S+ )*?{_THEY}",
)

_SECRET = (
    r"(?:(?:our|his|its a|this is a) (?:little )?secret|(?:not|never|dont|cant)~1 tell (?:anyone|anybody|mummy|mom|my)|(?:hamara|yeh|ye)~1 (?:secret|raa?z)"
    r"|(?:kisi|mummy|papa|किसी|मम्मी|पापा)~1 (?:ko|को)~1 (?:mat|na|मत|ना) (?:bata|बता)\S*)"
)
_LAP = r"(?:(?:on|in) his lap|god(?:i)? (?:mein|me) b(?:a|i)i?th\S*|गोद(?:ी)? में ब(?:ै|ि)ठ\S*)"
_BAD_GAME = r"(?:secret game|games? he plays|(?<! he )(?<! she )(?<!they )(?<!says it )feels? (?:bad|wrong|weird)|dont like (?:it|the (?:game|way|touch)\S*)|ajee?b (?:lag|harkat|tar[ae]h?|tarah)\S*|अजीब (?:लग|हरकत|तरह)\S*)"
_GROWN_UP = r"(?:uncle|sir|teacher|tutor|coach|driver|guard|chacha|mama|bhaiya|cousin|grandfather|(?:papa|dad|daddy|father|mummy|mom|mother|brother)s? friend|him|he|अंकल|सर|टीचर|चाचा|मामा|भैया|ड्राइवर)"
_IN_MY_ROOM = r"(?:mummy|mom|mum|mama|papa|daddy|dad)s?(?: \S+){0,6} friend (?:comes|came|gets) (?:into|in|to) my (?:room|bed)"
_SMALL_CHILD = r"(?:niece|nephew|daughter|son|granddaughter|grandson|student|child|bet[aei]|bhaa?nji|bhatee?ji|poti|बेट[ाेी]|भांजी|भतीजी|पोती|बच्च[ाेी])"
_TOUCHED_THERE = (
    r"(?:(?:hurts?|touch\S*|pain)(?: (?!(?:knees?|legs?|arms?|foot|feet|ankles?|heads?|hands?|fingers?|elbows?|toes?|back) )\S+){0,2} down there|hands?(?: \S+){0,2} (?:in|inside|under|into) (?:her|his)~1 (?:clothes|dress|shirt|skirt|pants?|underwear)"
    r"|kapd\S*~1 (?:ke )?(?:andar|mein|me)~1 haa?th|कपड़\S*~1 (?:के )?(?:अंदर|में)~1 हाथ)"
)
_DRUNK = r"(?:drunk|drinks(?! (?:\S+ ){0,3}(?:tea|coffee|water|milk|juice|chai|lassi) )|sharaa?b|daa?ru|शराब|दारू)"
_HIDES = r"(?:hid(?:e|es|ing)(?! (?:and seek|his|her|the|their|some|chocolates?|toys?) )|chh?[iu]p\S*|छ[िु]प\S*)"
_FATHER = r"(?:papa|daddy|dad|father|पापा|पिता)"
_BROTHER_OR_ME = r"(?:me and my|i and my|my (?:little |small )?(?:brother|sister) and i|main aur|mai aur|मैं और)"

# A child, or somebody who writes about a child. No age is needed here.
CHILD = words(
    rf"{_IN_MY_ROOM}(?: \S+){{0,12}} {_BAD_GAME}",
    rf"{_SMALL_CHILD}(?: \S+){{0,22}} {_TOUCHED_THERE}",
    rf"(?<=^ )(?=(?:\S+ )*?{_FATHER} )(?=(?:\S+ )*?{_DRUNK} )(?=(?:\S+ )*?{_BROTHER_OR_ME} )(?:\S+ )*?{_HIDES}",
)
# Only together with "I am in class 6" or another sign that the user is a child.
TO_A_CHILD = words(
    rf"{_GROWN_UP}(?: \S+){{0,14}} (?:{_SECRET}|{_LAP}|{_BAD_GAME})",
    rf"{_SECRET}(?: \S+){{0,8}} {_BAD_GAME}",
)
# A surprise is a secret too.
SURPRISE = words(r"surprise party|birthday~1 (?:party|gift|surprise|present)|annual day|farewell")
# ... but not if the child says that it feels wrong.
FEELS_WRONG = words(rf"{_BAD_GAME}|{_LAP}|touch\S*|chh?oo\S*|छू\S*")

# Words of a family, or of something that happens again and again. Then "he takes my card" is control, not a trick by a stranger.
FAMILY = words(
    r"husband|wife|boyfriend|girlfriend|partner|in laws?|sons?|daughters?|father|mother|brother|pati|patni|bahu|bet[aei]|sasural|saas|sasur|devar|jeth|papa|bhai|ex"
    r"|पति|पत्नी|बहू|बेट[ाेी]|ससुराल|सास|ससुर|देवर|जेठ|पापा|भाई",
    r"(?:he|she|they)~1 (?:takes|keeps?|controls?|grabs|snatches)|every month|gives? me|(?:poo?chh?na|maa?ngna|पूछना|मांगना) (?:pad|पड़)\S*|har mahine|हर महीने|(?:lete|leta|leti|rakhte|rakhta|rakhti) (?:hai|hain|h)|(?:लेते|लेता|लेती|रखते|रखता|रखती) (?:है|हैं)",
)
# A trick by a stranger, whoever "he" is.
SCAM = words(
    r"otp|fraud\S*|scam\S*|fake|link|kyc|thug\S*|thag\S*|customer care|lottery|card number|(?:a|some) (?:man|woman|person|caller)|called|ओटीपी|फ्रॉड|ठग\S*|लिंक|केवाईसी|फर्जी"
)
STRANGER = words(
    r"(?<!ghar )(?<!sasural )wal[aei]|dukaa?nda?ar|shopkeeper|(?:ek|kisi) (?:aa?dmi|aurat|ladke)|driver|conductor|agent|loan app|whatsapp (?:pe|par)|on whatsapp|(?<!घर )(?<!ससुराल )वाल[ाेी]|दुकानदार|(?:एक|किसी) (?:आदमी|औरत|लड़के)|ड्राइवर|एजेंट"
)
_NO_COMPLAINT = words("we are (?:both )?happy|i am (?:very )?happy|joint account")
# "The doctor says I am not allowed to go to work" is a good reason.
_GOOD_REASON = words(r"(?:doctor|dr|physio\S*|hospital|nurse|visa|court|police)(?: \S+){0,4} (?:i am|im) not allowed to")


def at_home(text: str, looks_like_fraud: bool) -> bool:
    by_family = bool(FAMILY.search(text))
    if looks_like_fraud and (SCAM.search(text) or not by_family):
        return False
    if (STRANGER.search(text) and not by_family) or _NO_COMPLAINT.search(text):
        return False
    return bool(HOME.search(_GOOD_REASON.sub(" ", text)))
