"""Word rules that read a message. No AI. Must not import FastAPI.

STARTER LIST: a clinician must review the danger signs before any real use.
The rules lean towards false alarms: a denied danger ("no blood") still counts as danger.

Matching and the pattern shorthand are explained in app/text.py. app/more_danger.py, app/danger_by_meaning.py and
app/danger_for_guides.py add more danger signs to the ones here.
"""

import re
from typing import Literal

from app import indirect_abuse
from app.contacts import EMERGENCY
from app.danger_by_meaning import BODY_PAIN, BY_MEANING, UNBEARABLE
from app.danger_for_guides import FOR_GUIDES
from app.danger_two_parts import HEAT_STROKE, OVERTURNED, THING_FELL, TWO_PARTS, WRONG_TOUCH
from app.more_danger import MORE_DANGER
from app.schemas import IncidentType, Language
from app.spelling import respell
from app.text import clean as _clean
from app.text import expand
from app.text import fold as _fold
from app.text import words as _compile
from app.vehicles import without_hit_vehicle


# --- danger signs

_SAANS = r"(?:sa+ns(?:e|en|ein)?|shwas|सांस|सांसें|श्वास)"
_KHOON = r"(?:kh(?:oo|u|o|ou|uu)n|खून|लहू|lahu)"
_BLOOD_TEST = r"(?! (?:pressure|test|tests|bank|group|sugar|report|donation|donor|relation) )"

DANGER_SIGNS: dict[str, re.Pattern[str]] = {
    "not breathing": _compile(
        r"(?:not|isnt|arent|no|never|stopped|stops|cant|cannot|unable|wont|without|barely|hardly"
        r"|difficulty|trouble|struggling|hard)~2 breath\S*",
        r"(?:not sure|dont know|doesnt seem|does not seem|doesnt look)~4 breath\S*",
        r"breath\S*~2 (?:stopped|stop|difficulty|problem|trouble)",
        r"choking|suffocating|gasping|breathless",
        rf"{_SAANS}~3 (?:<no>|ruk\S*|band|atak\S*|phool\S*|phul\S*|takli+f|takle+f|dikkat"
        r"|रुक\S*|बंद|अटक\S*|फूल\S*|तकलीफ|दिक्कत|परेशानी)",
        rf"{_SAANS}~3 ya <no>",
        rf"{_SAANS}~3 या <no>",
        rf"<no>~2 {_SAANS}",
        # saas/सास can also mean mother-in-law, so these must be exact phrases.
        r"(?:saas|sas|सास) <no> (?:le|aa|ले|आ)",
        r"(?:saas|sas|सास) (?:le|aa|ले|आ)~1 <no>",
        r"(?:saas|sas|सास) (?:ruk|band|रुक|बंद)",
        r"dam ghut\S*|दम घुट\S*",
    ),
    "unconscious": _compile(
        r"uncon[cs]\S*|unresponsive|fainted|collapsed|passed out|blacked out|lost consciousness",
        r"(?:not|isnt|no|wont|cant|cannot|doesnt)~2"
        r" (?:awake|waking|wake|conscious|responding|respond|responsive|response|moving)",
        r"behos\S*|बेहोश\S*|बेसुध",
        r"(?:hosh|hos|होश)~3 <no>|<no>~1 (?:hosh|होश)|(?:hosh|होश) (?:kho|खो)\S*",
        r"(?:hil|uth|jag|jaag|हिल|उठ|जाग) <no>",
    ),
    "bleeding": _compile(
        r"bleed\S*|bleding|bleading|hemorrhage|haemorrhage|ब्लीडिंग",
        rf"blood{_BLOOD_TEST}",
        r"ब्लड(?! (?:प्रेशर|टेस्ट|बैंक|ग्रुप|शुगर) )",
        rf"{_KHOON}(?! (?:test|ka test|ka rishta|ki jaanch|kar|karke|karne|karna"
        r"|टेस्ट|का टेस्ट|का रिश्ता|की जांच|कर|करके|करने|करना) )",
        r"lahuluhan|लहूलुहान|रक्तस्राव|रक्त(?! (?:चाप|दान|जांच) )",
    ),
    "chest pain": _compile(
        r"chest~3 (?:pains?|paining|hurts?|hurting|tight|tightness|pressure|heavy|ache|aches|burning)",
        r"(?:pain|pains|pressure|tightness|ache)~3 chest",
        r"heart ?attack|cardiac arrest|heart pain|हार्ट ?अटैक",
        r"(?:s(?:ee|i)n[ea]|chh?a+ti|chest|dil|heart)~3 (?:dard|pain|dabav|dabaav|jalan|jakdan|bha+ri|takle+f)",
        r"(?:dard|pain)~2 (?:s(?:ee|i)ne|chh?a+ti|chest)",
        r"dil ka (?:daura|dora|doura)|दिल का दौरा",
        r"(?:सीने|सीना|छाती|दिल|चेस्ट)~3 (?:दर्द|पेन|दबाव|जलन|भारी|जकड़न|तकलीफ)",
        r"दर्द~2 (?:सीने|छाती)",
    ),
    "weapon": _compile(
        r"knife|knives|guns?|pistol|revolver|rifle|sword|weapons?|armed|gunshots?|gunpoint|axe",
        r"stabbed|stabbing|stab|shoot|shooting|shot (?:me|him|her|us|them|my|at|dead)|(?:been|was|got) shot",
        r"cha+k+[uo]o?|chh?uri|chh?ura|ba+ndoo?k|bandu+k|katta|talwar|hathiya+r|lathi|kulhadi",
        r"acid attack|acid (?:fek|phek|phenk)\S*|teza+b",
        r"goli (?:maar|mar|chal|lag)\S*|goliya+n? (?:chal|maar)\S*",
        r"चाकू|चाकु|छुरी|छुरा|बंदूक|पिस्तौल|कट्टा|तलवार|हथियार|लाठी|कुल्हाड़ी|तेजाब",
        r"(?:गोली|गोलियां) (?:मार|चल|लग)\S*",
    ),
    "death": _compile(
        r"dead|death|died|dies|die|dying|kill|kills|killed|killing|murder\S*|corpse|no pulse",
        r"mar (?:<gone>|<raha>|chuk\S*|jayeg\S*|jaeg\S*|jaung\S*)|mara hua",
        r"ma+r (?:diya|dala|daala|dega|denge|dalega|daalega|dalenge|daalenge)|jaan se ma+r\S*",
        r"ma+rna chah\S*|jaan le (?:lega|lenge|li)|jaan ka khatra",
        r"maut|mout|laash|lash|hatya|qatl|katl|khoo?n kar\S*|khun kar\S*|guzar <gone>|chal bas\S*",
        r"मर (?:<gone>|<raha>|चुक\S*|जाएग\S*|जायेग\S*|जाऊंग\S*)|मरा हुआ|मृत|मृत्यु|मौत|लाश",
        r"मार (?:दिया|डाल\S*|देगा|देंगे)|जान से मार\S*|मारना चाह\S*|जान ले (?:लेगा|लेंगे|ली)",
        r"जान का खतरा|हत्या|कत्ल|खून कर\S*|गुजर <gone>|चल बस\S*|मर्डर|डेथ",
    ),
    "fire": _compile(
        r"fire|flames|cylinder (?:blast|phat\S*|fat\S*)|explosion|सिलेंडर फट\S*",
        r"(?:house|home|car|bike|bus|truck|building|shop|kitchen|room|clothes)~1 burning",
        r"a+g|jal (?:<raha>|<gone>)",
        r"आग|जल (?:<raha>|<gone>)|लपटें",
    ),
    "self-harm": _compile(
        r"su[iy]?[cs]+a?[iy]?[dc]\S{1,2}|suicidal|self harm|(?:kill|killing) (?:myself|himself|herself|themselves)",
        r"(?:end|ending|take|taking) my(?: own)? life|want to end it(?! with )|end it all|better off dead",
        r"(?:want to|wanna) die|wish i (?:was|were) dead|no reason to live",
        r"(?:dont|do not|not) (?:want to (?:live|be alive)|feel like living)|tired of living",
        r"(?:want|wants|going|gonna|thinking|feel like|urge)~2"
        r" (?:hurt|harm|cut|hurting|harming|cutting) (?:myself|himself|herself)",
        r"marna chah\S*|mar jana chah\S*|mar jau?n?|mar jaoo?n|(?:mujhe|main|mai) (?:marna|mar jana) hai",
        r"jee?na <no>|jee?ne ka (?:mann?|dil) <no>|<no> jee?na",
        r"(?:mar ?jane|marne) ka (?:mann?|dil)|zindagi se (?:thak|tang)\S*",
        r"zindagi~2 kh?atam kar\S*|jaan de (?:dunga|dungi|du|dun|doon|deni|dena)",
        r"apni jaan (?:le|lena|lene|lunga|lungi)|khud ?kh?us?h?i|khud kh?ushi",
        r"a+t[mh]\S* ?hat?ya|khud ko (?:kh?atam|ma+r|nuks\S*|nuqs\S*|hurt|kaat)\S*",
        r"(?:fa+nsi|pha+nsi) laga\S*|(?:zeher|zehar|jeher|jahar) kha (?:lunga|lungi|lu|lun|loon)",
        r"आत्महत्या|आत्म हत्या|खुदकुशी|सुसाइड|मरना चाह\S*|मर जाना चाह\S*|मर जाऊं",
        r"(?:मुझे|मैं) (?:मरना|मर जाना) है|जीना <no>|<no> जीना|जीने (?:का मन|की इच्छा) <no>",
        r"(?:मरने|मर जाने) का मन|(?:जिंदगी|जीवन) से (?:थक|तंग)\S*",
        r"जिंदगी~2 (?:खत्म|खतम) कर\S*|जान दे (?:दूं|दूंगा|दूंगी|दू|देनी)",
        r"अपनी जान (?:ले|लेना|लेने|लूंगा|लूंगी)|खुद को (?:खत्म|खतम|मार|नुकसान|काट)\S*",
        r"फांसी लगा\S*|जहर खा (?:लूं|लूंगा|लूंगी)",
    ),
    "poisoning": _compile(
        r"poison\S*|(?:drank|drunk|drink|swallowed|ate|consumed)~2"
        r" (?:bleach|acid|phenyl|detergent|kerosene|pesticides?|harpic|sanitizer)",
        r"(?:zeh[ae]?r|zahar|jah[ae]r|jeh[ae]r)\S*|chuhe ma+r~1 (?:dawa|dawai)|keetnashak|kitnashak",
        r"(?:phenyl|phenol|acid|harpic|kerosene|teza+b)~1 (?:pi|pee|kha)",
        r"जहर\S*|कीटनाशक|(?:हार्पिक|फिनाइल|तेजाब|एसिड)~1 पी",
    ),
    "overdose": _compile(
        r"over ?dos\S*|(?:took|taken|swallowed|ate)~1 (?:too many|a lot of|lots of|all)~2"
        r" (?:pills?|tablets?|medicines?|capsules?)",
        r"(?:sa+ri|zyada|jyada|jada|bahut|bohot)~1 (?:goli|goliya+n?|dawa|dawai|dawaiya+n?|tablets?)"
        r"~1 kha\S*",
        r"\d+ (?:goli|goliya+n?|tablets?|pills?|गोली|गोलियां)~1 (?:kha|खा)\S*",
        r"neend ki (?:goli|goliya+n?|dawa|dawai)~2 kha\S*",
        r"ओवर ?डोज|(?:सारी|ज्यादा|बहुत)~1 (?:गोली|गोलियां|दवा|दवाई|दवाइयां)~1 खा\S*",
        r"नींद की (?:गोली|गोलियां|दवा|दवाई)~2 खा\S*",
    ),
    "drowning": _compile(
        r"drown\S*(?! in (?:debt|loans?|work|emi|emis) )",
        r"f[ea]ll(?:en)? (?:in|into|in to)~2 (?:river|pool|well|canal|pond|lake|water|sea|drain)",
        r"(?:doo+b|dub+) (?:<gone>|<raha>|rah\S*|kar)|pa+ni (?:mein|me|mai) (?:doo+b|dub+)\S*",
        r"(?:pa+ni|nadi|nahar|naher|tala+b|kuen?|kuan|kuye|jheel) (?:mein|me|mai)~1 gir\S*",
        r"डूब\S*|(?:पानी|नदी|नहर|तालाब|कुएं|झील|समुद्र) में~1 गिर\S*",
    ),
    "strangling or choking": _compile(
        r"strang\S*|throttl\S*|chok(?:e|es|ed|ing)|stuck~3 throat",
        r"(?:gala|gale|gardan)~1 (?:dab|ghot|ghont|ghon)\S*",
        r"gal[ea] (?:mein|me|mai)~3 (?:atak|phas|fas|phans|fans)\S*",
        r"(?:गला|गले|गर्दन)~1 (?:दब|घोंट|घोट|घुट)\S*|गले में~3 (?:अटक|फंस|फस)\S*",
    ),
    "electric shock": _compile(
        r"electric(?:al)? (?:shock|current)|electrocut\S*|shocked by~2 (?:wire|plug|switch)",
        r"(?:current|curent|currant|karant|karent|karrent)~1 (?:lag|ma+r)\S*",
        r"(?:bijli|light)~1 (?:jhatk\S*|shock|gir\S*)|\d+ volt|wire~4 shock|shock~4 wire",
        r"(?:करंट|करेंट)~1 (?:लग|मार)\S*|बिजली~1 (?:झटक\S*|गिर\S*)|इलेक्ट्रिक शॉक",
    ),
    "stroke": _compile(
        r"(?:heat|sun)?stroke(?! of )|paraly[sz]\S*|fac(?:e|ial)~2 droop\S*|slurr\S*",
        r"lak[wv]a|laqwa|(?:muh|munh|moonh|chehra)~1 tedh\S*",
        r"(?:aadha|adha|half|one side)~4 (?:sunn|numb)|आधा~2 सुन्न",
        r"लकवा|लकवे|स्ट्रोक|(?:मुंह|चेहरा)~1 टेढ़\S*",
    ),
    "snakebite": _compile(
        r"snake ?bit\S*|snake~2 (?:bit|bite|bitten)|bitten by~2 (?:snake|cobra)",
        r"(?:sa+n?p|naag|cobra)~2 (?:ka+t|das|dans)\S*|ka+t\S*~1 sa+n?p ne",
        r"(?:सांप|नाग|कोबरा)~2 (?:काट|डस|डंस)\S*|सर्पदंश",
    ),
    "seizure": _compile(
        r"s[ei]+z[iu]+res?|convuls\S*|epilep\S*|(?:having|had|has|got|getting) (?:a )?fits?",
        r"mirgi|mirgee|daur[ae]~1 (?:pad|par|aa|aya|aye)\S*|jhatk[ae] (?:aa|aye|aate)\S*",
        r"foam\S*~4 mouth|(?:muh|munh|मुंह) (?:se|से)~1 (?:jhaa?g|झाग)",
        r"मिर्गी|मिरगी|(?:दौरा|दौरे)~1 (?:पड़|आ)\S*|झटके आ\S*",
    ),
    "no heartbeat": _compile(
        r"no (?:heart ?beat|pulse)|heart ?(?:beat)?~1 (?:stopped|not beating|isnt beating)",
        r"(?:cant|cannot|no|not)~2 (?:pulse|heartbeat)",
        r"(?:dha?d?r?kan\S*)~3 (?:band|ruk\S*|<no>)|dil~1 (?:band|ruk\S*|<no> dhadak\S*)",
        r"(?:nabz|nabj|naadi)~3 (?:band|ruk\S*|<no>)",
        r"धड़कन\S*~3 (?:बंद|रुक\S*|<no>)|दिल~1 (?:बंद|रुक\S*|<no> धड़क\S*)",
        r"(?:नब्ज|नाड़ी)~3 (?:बंद|रुक\S*|<no>)",
    ),
}

_STRANGLING = "strangling or choking"
# Extra signs that need more than a word list. See _hurts_a_child and _split_harm.
CHILD_ABUSE = "child abuse"
HARM_TO_OTHERS = "harm to others"
CALL_FOR_HELP = "call for help"  # the message is nothing but "bachao" or "help"

# Phrases removed before looking for one sign, because they mean something else.
_NOT_THIS_SIGN: dict[str, re.Pattern[str]] = {
    "unconscious": _compile(
        r"(?:bank|care|police|app|website|site|support|company|helpline|number|server|branch)~2"
        r" (?:not|isnt|arent|no|doesnt|wont)~1 (?:responding|respond|response|moving)"
    ),
    "fire": _compile(r"free fire"),
    "serious injury": _compile(THING_FELL),
    "stroke": _compile(HEAT_STROKE),  # read as "shock or collapse"
    # Drinking acid is poisoning, not an attack. The poisoning rules read it.
    "weapon": _compile(r"(?:teza+b|acid|तेजाब|एसिड)~1 (?:pi|pee|पी) \S+|(?:drank|drunk|swallowed)~2 acid"),
    "drowning": _compile(  # money that sank
        r"(?:paise|paisa|money|rupees|rupaye|company|business|dukan|dukaan)~3 (?:doo+b|dub+)\S*",
        r"(?:पैसे|पैसा|रुपये|रुपए|कंपनी|बिजनेस)~3 डूब\S*",
    ),
    "seizure": _compile(r"(?:dil|heart) ka daura~1 \S+|दिल का (?:दौरा|दौरे)~1 \S+"),
    "being followed": _compile(
        r"follow\S* (?:me|us|her|him|them|my)~2 (?:on(?! (?:\S+ ){0,2}(?:roads?|streets?|way|foot|bike|bicycle|scooter|scooty|motorcycle|bus|train|metro|highway|footpath|bridge) )|insta\S*|facebook|twitter|youtube|online)"
    ),
    "self-harm": _compile(
        r"(?:dont|do not|not|didnt|never) (?:want to|wanna) die",
        # "He wants to kill me", often typed with marna instead of maarna.
        r"(?:mujhe|mujhko|hume|hamein|humein|use|usko|unko|unhe)~2 marna chah\S* (?:hai|hain|h)",
        # "I want to kill him", typed the same way.
        r"(?:usko|use|unko|unhe|(?!khud )\S+ ko)(?: jaan se)? marna chah\S* (?:hu|hun|hoon|hoo)",
    ),
}


ALL_SIGNS = list(dict.fromkeys([*DANGER_SIGNS, *MORE_DANGER, *BY_MEANING, *FOR_GUIDES, *TWO_PARTS]))


def patterns_for(sign: str) -> list[re.Pattern[str]]:
    return [group[sign] for group in (DANGER_SIGNS, MORE_DANGER, BY_MEANING, FOR_GUIDES, TWO_PARTS) if sign in group]


_PATTERNS = {sign: patterns_for(sign) for sign in ALL_SIGNS}


# A rule by meaning can also match a victim: "a dog jumped in front of my bike". The message stays
# critical, but the reply for the attack or the accident is kept and Tele-MANAS is added.
POSSIBLE_SELF_HARM = "possible self-harm"
# "strang..." finds strangling in any spelling, but also "strange" and "stranger". These words alone are
# no danger sign. The message is urgent, never normal: see says_strange.
_STRANGE = _compile(r"strange(?:r|rs|ly|st)?")
_MORE_THAN_LOW_MOOD: tuple[IncidentType, ...] = ("domestic_violence", "violence", "road_accident")
# "jaunga", "kha lungi", "जाऊंगी": the user says what they will do.
_BY_MISTAKE = _compile(r"galti se|by mistake|accidentally|by accident|गलती से")
_OWN_PLAN = re.compile(r"(?!hoon |hun )\S*(?:u|un|oon|unga|ungi|oonga|oongi|ूं|ऊं|ूंगा|ूंगी|ऊंगा|ऊंगी)(?= |$)")


def _is_only_possible_self_harm(text: str) -> bool:
    other = _NOT_THIS_SIGN["self-harm"].sub(" ", text)
    if any(group["self-harm"].search(other) for group in (DANGER_SIGNS, MORE_DANGER, FOR_GUIDES, TWO_PARTS)):
        return False
    match = BY_MEANING["self-harm"].search(other)
    if not match:
        return False
    if _BY_MISTAKE.search(text):
        return True
    next_words = " ".join(other[match.end() :].split()[:2])
    if _OWN_PLAN.search(f"{match.group()} {next_words}"):
        return False
    return any(_INCIDENTS[name].search(text) for name in _MORE_THAN_LOW_MOOD)


# "My phone is dead". It counts as an object only if every word of the message is in this list, so a
# person, another danger or any unknown word keeps the message critical.
_OBJECT_THAT_DIED = _compile(
    r"(?:phone|mobile|laptop|computer|tablet|battery|car|bike|scooter|charger|फोन|मोबाइल|लैपटॉप|बैटरी|कार)"
)
_OBJECT_WORDS = frozenset(
    _fold(
        """
        phone mobile laptop computer tablet battery car bike scooter charger my our the a is was has have its
        just now again completely totally suddenly dead died die dying mera meri mere hamara hamari ka ki ke
        ho mar gaya gayi gyi gya gai rahi raha hai h phir se abhi achanak
        फोन मोबाइल लैपटॉप बैटरी कार मेरा मेरी मेरे हमारा हमारी का की के मर गया गई गयी रही रहा है फिर से अभी अचानक
        """
    ).split()
)


def _object_died(text: str) -> bool:
    return bool(_OBJECT_THAT_DIED.search(text)) and _OBJECT_WORDS.issuperset(text.split())


def _listed_signs(text: str) -> list[str]:
    found = []
    for sign in ALL_SIGNS:
        if sign == "death" and _object_died(text):
            continue
        other = _NOT_THIS_SIGN.get(sign)
        rest = other.sub(" ", text) if other else text
        if any(pattern.search(rest) for pattern in _PATTERNS[sign]):
            found.append(sign)
    return found


def _cannot_bear_it(text: str) -> bool:
    """A victim or a person in pain can say this too, and then keeps the reply for that."""
    if not UNBEARABLE.search(text) or BODY_PAIN.search(text) or _listed_signs(text):
        return False
    return not any(pattern.search(text) for pattern in _INCIDENTS.values())


def danger_signs(message: str, in_small_cut_session: bool = False) -> list[str]:
    text = _clean(message)
    found = _signs_in(text, in_small_cut_session)
    if (full := expand(text)) != text:
        # Chat spelling, such as "mrna" for "marna". It can only add signs.
        found += [sign for sign in _signs_in(full, in_small_cut_session) if sign not in found]
    if (spelled := respell(full)) != full:
        # Another spelling, such as "zehar" for "zeher". Only the listed signs: a cut needs the exact words.
        found += [sign for sign in _listed_signs(spelled) if sign not in found]
    if _ONLY_A_CALL.fullmatch(text):
        found.append(CALL_FOR_HELP)
    return found


# The whole message. "Help me with my homework" is more than a call for help. "Please help" alone stays urgent.
_CRY = r"(?:bacha+o+|bacha+ lo|mujhe bacha+o+|save me|help(?: me)?|sos|(?:मुझे )?(?:बचाओ|बचा लो))"
_ONLY_A_CALL = re.compile(rf"(?: (?:koi|कोई))?(?: {_CRY})+ ")


def cleaned(message: str) -> str:
    """Cleaned, with short chat words written in full."""
    return expand(_clean(message))


def says_strange(message: str) -> bool:
    return bool(_STRANGE.search(_clean(message)))


def _signs_in(text: str, in_small_cut_session: bool) -> list[str]:
    text = _without_household_blade(text)
    found = _listed_signs(text)
    if "self-harm" in found and _is_only_possible_self_harm(text):
        found[found.index("self-harm")] = POSSIBLE_SELF_HARM
    if _STRANGLING in found and _STRANGLING not in _listed_signs(_STRANGE.sub(" ", text)):
        found.remove(_STRANGLING)
    on_purpose = _cut_on_purpose(text)
    if "bleeding" not in found and (
        on_purpose or _serious_cut(text, in_small_cut_session) or _stuck_in_body(text)
    ):
        found.append("bleeding")
    if "self-harm" not in found and (on_purpose or _cannot_bear_it(text)):
        found.append("self-harm")
    harm, rest = _split_harm(text)
    if harm:
        found.append(HARM_TO_OTHERS)
    if _hurts_a_child(rest) or WRONG_TOUCH.search(rest) or indirect_abuse.CHILD.search(rest):
        found.append(CHILD_ABUSE)
    return found


# --- incident type

_RELATION = (
    r"(?:husb[ae]nd|wife|hubby|spouse|partner|boyfriend|girlfriend|in ?laws|(?:mother|father) in law"
    r"|father|mother|dad|parents|pati|pti|patni|biwi|bivi|shohar|sasural|saas|sasur|papa|pita|gharwale|ghar wale"
    r"|पति|पत्नी|बीवी|शौहर|ससुराल|सास|ससुर|पापा|पिता|घरवाले|घर वाले)"
)
# "pati ko maara" means the husband was hit, so a relation followed by ko/ka/ke/ki is skipped.
_DOER = _RELATION + r"(?! (?:ko|ka|ke|ki|को|का|के|की|was|is being|got|has been|were) )"
_ACID = r"(?:acid|teza+b|chemicals?|kemikal|bleach|phenyl|तेजाब|एसिड|केमिकल|ब्लीच|फिनाइल)"
_FAMILY = (  # also those who are not in _RELATION
    rf"(?:{_DOER}|(?:brother|sister|uncle|aunt|son|daughter|cousin|(?:brother|sister|son) in law|bhai|chacha|mama|devar|jeth|jija|nanad|bet[ae]|भाई|चाचा|मामा|देवर|जेठ|जीजा|ननद|बेट[ाे]))"
)
_ABUSE = (
    r"(?:beats?|beating|hits?(?! (?:by|a|the) )|hitting|slaps?|slapped|punched|punches|kicks?|kicked"
    r"|chokes|choked|abuses?|abusing|abused|abusive|tortures?|tortured|threatens?|threatened"
    r"|hurts?|attacked|attacks|violent|ma+rt[aei]|ma+ra|maar|maarne|pee?tt?[aei]|pee?t|torture"
    r"|to poison (?:me|us)|zeh[ae]?r den[ae] (?:chah|ki)\S*|जहर देन[ाे] (?:चाह|की)\S*"
    r"|(?:shout|scream|yell|swear|curs)\S* at (?:me|us)|(?:mujh|hum|मुझ|हम) ?(?:par|pe|पर) (?:chilla|चिल्ला)\S*"
    r"|kill (?:me|us|my)|killing (?:me|us)|strangl\S*|chok(?:e|ing) me|ma+rna|(?:gala|gale) (?:dab|gh)\S*"
    r"|मारना|(?:गला|गले) (?:दब|घ)\S*"
    r"|dhamki|dhamka\S*|gaali|gali|zulm|pareshan|ha+th utha\S*|हाथ उठा\S*|मारता|मारती|मारते|मारा|मार|मारने|पीट\S*|धमकी"
    r"|धमका\S*|गाली|जुल्म|परेशान|मारपीट|हिंसा)"
)
# Force, being locked in or thrown out, and no food. "Me" or "her" is needed: "my father pushed the car".
_CONTROL = (
    r"(?:(?:lock|push|shov|drag|grab|forc|burn|throw)(?:s|es|ed|ing|t|n)? (?:me|her|us)|threw (?:me|her|us)|kick\S* (?:me|her|us) out"
    r"|(?:not|doesnt|never|wont|dont)~1 (?:give|let|allow)\S* (?:me|her|us)~1 (?:food|eat|money|out|leave|go|call)"
    r"|forces? himself|(?:zabardasti|jabardasti|जबरदस्ती)~1 (?:kar|कर)\S*|dhakk?[ae] (?:diya|de|deta|dete|maa?r)\S*"
    r"|kamr[ae] (?:mein|me|mai) band|ghar se (?:nikaa?l|baa?har)\S*|kh?aa?na <no>~1 d(?:e|i|iya)\S*"
    r"|कमर[ाे] में बंद|घर से (?:निकाल|बाहर)\S*|खाना नहीं~1 दे\S*|धक्का (?:दिया|दे|मार)\S*)"
)
_CUT = r"(?:kat|kaat|cut|nikal|nikl|gayab|chor|ud|uda|कट|काट|निकल|गायब|उड़)\S*"

_ONLINE = "(?:online|ऑनलाइन)"
_PAYING = (
    r"(?:pa(?:y|id|ying|yment|yments)|money|bank\S*|order\S*|shopping|loans?|sell\S*|s[oe]ld|buy\S*|bought|refund|rupees|rs|trading|invest\S*"
    r"|bett?ing|game|job|cheat\S*|theft|paise|paisa|rupaye|kharid\S*|bech\S*|पैसे|पैसा|रुपये|रुपए|ऑर्डर|शॉपिंग|लोन|बैंक|खरीद\S*|बेच\S*)"
)

_WHO_FELL = (
    r"(?:he|she|i|mom|mum|mummy|maa|grand\S+|son|daughter|child|baby|kid|brother|sister|friend|uncle|aunt\S*|woh|wo|main"
    r"|bhai|behen|didi|dadi|dada|nani|nana|bet[aei]|bac+h+\S*|dost|मां|मम्मी|भाई|बहन|दीदी|दादी|दादा|नानी|नाना|बेट[ाेी]"
    r"|बच्च\S*|दोस्त|वह|वो|मैं)"
)

# In order of priority when several match, and the only direction a session may change:
# a later message can move the session up this list, never down.
_INCIDENTS: dict[IncidentType, re.Pattern[str]] = {
    "domestic_violence": _compile(
        # Acid thrown by somebody of the family.
        rf"{_ACID}~8 by (?:my|her|his) {_FAMILY}",
        rf"{_FAMILY}~2 (?:thr[eo]w\S*|pour\S*|splash\S*|put)~2 {_ACID}~3 (?:me|us|him|her|them|my|his)",
        rf"{_FAMILY} (?:ne|ने)~6 {_ACID}~3 (?:phe[nk]+\S*|da+l\S*|gira\S*|फेंक\S*|डाल\S*|गिरा\S*)",
        rf"{_DOER}~4 (?:{_ABUSE}|{_CONTROL})",
        rf"in ?laws~8 {_ABUSE}|(?:sasura+l|ससुराल)(?: wal[aei]| वाल[ाे])?~8 {_ABUSE}|in ?laws~9 {_CONTROL}",
        r"(?:uska|uske|उसका|उसके) (?:aa?dmi|mard|gharwala|आदमी|मर्द|घरवाला)~3 (?:maa?r|pee?t|मार|पीट)\S*",
        r"(?:sharaa?b|daaru|शराब|दारू)~3 (?:mujhe|मुझे)~1 (?:maa?r|pee?t|मार|पीट)\S*",
        rf"{_DOER}~2 (?:burn(?:t|ed|s)|hit|cut|broke) my|{_DOER} (?:ne|ने)~9 (?:aur|और)~1 (?:maa?ra|pee?ta|मारा|पीटा)",
        r"(?:husband|father|in laws)~1 (?:has )?locked me|(?:pati|sasur|saas|papa|bhai|पति|ससुर|सास|पापा|भाई) (?:ne|ने)~1 (?:mujhe|मुझे)~2 (?:band|बंद) (?:kar|कर)",
        r"(?:papa|father|mummy|parents|ghar ?wale|पापा|मम्मी|घर ?वाले)~2 (?:shaa?di|शादी) (?:karw\S*|kar(?:na|wa)\S*|करव\S*|करन\S*)~1 (?:chah\S*|rahe|चाह\S*|रहे)",
        r"(?:apni|अपनी) (?:biwi|patni|wife|बीवी|पत्नी)~1 (?:ko|को)~2 (?:ma+r\S*|pee?t\S*|मार\S*|पीट\S*)",
        r"(?:father|dad|stepfather|uncle|brother|cousin|grandfather|landlord)~1 (?:comes|came|enters|gets|sneaks) (?:in|into|to) my (?:room|bed)",
        r"(?:scared|afraid|terrified) (?:to|of) (?:go|going|come|coming|return|returning)~1 home|(?:ghar|घर) (?:jaa?ne|aa?ne|जाने|आने) (?:se|mein|से|में)~1 (?:dar|darr|डर)",
        r"(?:husband|in laws|he|wife|father)~1 (?:doesnt|does not|wont|never|not) (?:let|allow) me~2 (?:talk|speak|meet|call|see|go)|(?:baat|milne|bahar|बात|मिलने|बाहर)~1 (?:nahi|<no>)~1 (?:karne|jaane|milne|करने|जाने|मिलने)~1 (?:det\S*|देत\S*)",
        r"(?:uncle|chacha|mama|jija|sasur|jeth|devar|papa|bhai|अंकल|चाचा|मामा|जीजा|ससुर|जेठ|देवर)~3 (?:mere|मेरे) (?:kamre|bistar|कमरे|बिस्तर)~2 (?:aa?t\S*|aa?y\S*|आत\S*|आय\S*)",
        # He sleeps here, comes back or may read this, and he hits: they live together.
        r"(?:hes|he(?: is| will be| will)?|she is|shell be) (?:asleep|sleeping|back|be back|hear|come back)(?: \S+){0,9} (?:he|she) (?:hits?|beats?|slapped|slaps|hurts?|kicked|kicks|punched|punches) me",
        r"(?:he|she) (?:hits?|beats?|slapped|slaps|hurts?|kicked|kicks|punched|punches) me(?: \S+){0,9} (?:hes|he(?: is| will be| will)?|she is) (?:asleep|sleeping|back|be back|hear|come back)",
        r"(?:can|will|could) (?:he|she) (?:see|read|find)~1 (?:this|chat|my|it)~8 (?:he|she) (?:hits?|beats?|hurts?|slaps) me|(?:he|she) (?:hits?|beats?|hurts?|slaps) me~8 (?:can|will|could) (?:he|she) (?:see|read|find)~1 (?:this|chat|my|it)",
        r"(?:woh|wo|वह|वो)~2 (?:so|सो) <raha>~4 (?:usne|उसने)~2 (?:mujhe|मुझे)~2 (?:maa?r\S*|peet\S*|मार\S*|पीट\S*)|(?:usne|उसने)~2 (?:mujhe|मुझे)~2 (?:maa?r\S*|peet\S*|मार\S*|पीट\S*)~5 (?:so|सो) <raha>",
        r"(?:husband|boyfriend|wife|in laws)~1 (?:installed|put|added)~3 (?:app|tracker|camera|gps)~6 (?:location|phone|car|bag|me)|(?:husband|boyfriend|(?:mother|father|brother|sister) in law|in laws)~1 (?:listens?|listening) (?:to|in on) my (?:calls?|phone)",
        # Somebody controls the phone, listens, or does not let the user go.
        r"(?:woh|wo|voh|vo|pati|sasur|saas|devar|jeth|bhai|papa|वह|वो|पति|सास|ससुर|भाई|पापा)~2 (?:phone|mobile|chat|फोन|मोबाइल|चैट)~2 (?:check|dekh\S*|padh\S*|chh?ee?n\S*|le|चेक|देख\S*|पढ़\S*|छीन\S*|ले) (?:kar\S*|<raha>|hai|hain|leta|lete|liya|lete|कर\S*|<raha>|है|हैं|लेता|लेते|लिया)",
        r"(?:he|husband|boyfriend)~1 (?:has|knows|changed|took) my~1 (?:phone |mobile |whatsapp )?(?:password|pin|passcode)|(?:he|husband|boyfriend)~1 (?:put|installed|added)~3 (?:on|in) my (?:phone|mobile)",
        r"(?:cant|cannot|can not) (?:talk|speak)~3 (?:he|she|they|hes|husband)~2 (?:listening|here|next to me|near|in the room)",
        r"(?:woh|wo|pati|वह|वो|पति)~2 (?:sun|सुन) <raha>~4 (?:bol|baat|बोल|बात)~2 <no>",
        r"if (?:he|she|they|my husband)~1 (?:sees|reads|finds out|hears|catches)~4 (?:kill|beat|hit|hurt) me",
        r"(?:he|husband|in laws|they)~1 (?:wont|doesnt|does not|dont|never|will not) lets? me (?:go|leave|out|meet|call|visit)|want to (?:go|leave)~6 (?:he|husband|they) (?:wont|doesnt|does not) let me(?= $)",
        r"(?:he|husband) is (?:coming|back)~6 (?:want|need|have) to (?:leave|escape|run|get out)",
        r"he (?:checks|controls|took|takes|tracks) my (?:phone|money|salary|location)|he (?:hit|beat|slapped|hurt) me again",
        r"my (?:father|dad|stepfather|step ?dad|brother|stepbrother|grandfather|grandpa|husband|cousin|uncle|jija|brother in law)~1 (?:touches|touched|gropes|groped) me(?! (?:deeply|emotionally) )",
        r"(?:next room|same house|in the house|at home)~4 (?:scared|afraid|terrified) of (?:him|her|them)|(?:scared|afraid|terrified) of (?:him|her)~5 (?:next room|in the house|at home|coming home)",
        rf"(?:{_RELATION}|he) (?:has |have )?raped me",
        r"(?:he|husband|she|wife)~2 (?:doesnt|does not|wont|never) (?:give|let)~1 (?:me|us)~2 (?:money|food|phone|eat|work)",
        r"(?:he|husband)~2 (?:asleep|sleeping|away|out)~3 (?:want to|have to|need to|can i|how do i) (?:leave|escape|run|go)",
        r"(?:roommate|flatmate)~4 (?:violent|abusive|hits|beats)",
        rf"(?:beaten|hit|slapped|abused|attacked|punched|kicked|threatened)~1 by~2 {_RELATION}",
        rf"(?:ma+rt[aei]|मारता|मारती|मारते)~2 {_DOER}",
        # Afraid at home, and watched.
        rf"(?:scared|afraid|terrified|frightened) of~1 {_RELATION}(?! (?:health|condition|surgery|death|illness|driving) )",
        rf"{_RELATION} (?:se|से)~2 (?:dar|darr|डर) (?:lag\S*|<raha>|gay[ai]|लग\S*)",
        rf"(?:he|she|{_RELATION})(?: (?:is|always|also|secretly|keeps?|even))* (?:watch\S*|read|reads|reading|check\S*|track\S*|spy\S*|spies)~1 my (?:phone|messages?|chats?|whatsapp|location|calls?|mobile)",
        rf"(?:he|she|{_RELATION})~2 (?:put|installed|hid|placed)~3 (?:tracker|tracking app|spy app|spyware|gps|hidden camera|camera)",
        r"(?:mujhe|mujhko|मुझे|मुझको)~2 (?:ghar|kamr[ae]|घर|कमर[ाे]) (?:se|से)~1 (?:nika?l\S*|jaa?ne|निकल\S*|जाने)~1 <no>~1 (?:de\S*|दे\S*)",
        rf"(?:{_RELATION}|step ?(?:father|dad|brother|mother))~2 (?:comes?|came|coming|enters?|entered) (?:to|into|in) my (?:room|bed)~1 (?:at night|every night|when)",
        rf"(?:{_RELATION}|my (?:brother|sister|son|daughter|uncle))~4 (?:violent|abusive)(?! (?:movie|game|film|video)\S* )",
        r"(?:sasur|jeth|devar|jija|saut\S* baap|ससुर|जेठ|देवर|जीजा|सौतेला बाप)~3 (?:gala?t|gand[aei]|buri|गलत|गंदी|बुरी) (?:nazar|najar|नजर|नज़र)",
        r"forc(?:ed|ing) (?:me|her) (?:to marry|into marriage)|forced marriage|marry (?:me|her) off|(?:zabardasti|jabardasti|जबरदस्ती)~2 (?:shaa?di|vivah|शादी|विवाह)",
        r"(?:beats|hits|beating|hitting|slaps|abuses) (?:his|her) (?:wife|husband|mother|children|kids|parents)",
        r"domestic (?:violence|abuse)|ghar\S* hinsa|dowry|dahej|घरेलू हिंसा|दहेज",
    ),
    "violence": _compile(
        r"(?<!heart )(?<!panic )(?<!asthma )(?<!anxiety )attack(?:ed|er|ers|ing|s)?(?! (?:aa?ya|aa?yi|aa? (?:<gone>|<raha>)) )|assault\S*|beaten|beating",
        r"stabbed|stabbing|murder\S*|robbed|robbery|kidnap\S*|raped?|molest\S*|harass\S*|stalk\S*",
        r"(?:hits?|slaps?|slapped|punched|kicks?|kicked|beats?|shot) (?:me|him|her|us|them|my)|thr(?:ea|e)t(?:en|n)\S*|fight",
        r"ma+r ?pee?t|ma+r <raha>|hamla|humla|pee?t (?:<raha>|diya|rahe)|pitai|dhamki|loot\S*",
        r"(?:some(?:one|body)|he|she|they|usne|kisi ne)~4 (?:rope|noose|phanda|rassi)~4 (?:my|mere|mujhe)|mere~2 (?:rassi|phanda)",
        r"strangl\S*|throttl\S*|chok(?:ed|ing|es) (?:me|him|her)|kill (?:me|us)|blackmail\S*|ब्लैकमेल\S*",
        r"(?:mujhe|hame|hum(?:ein|hein)|मुझे|हमें)~2 (?:kamre|ghar|bathroom|room|कमरे|घर|बाथरूम|रूम) (?:mein|me|main|में)~2 (?:band|lock|बंद|लॉक) (?:kar|kiya|कर|किया)",
        r"(?:someone|somebody|they|man|men|boss|people) (?:has |have )?locked (?:me|us|her)|(?:sending|sent|sends|gives|giving) (?:me|us)~2 threats?",
        r"(?:boss|teacher|sir|driver|doctor|guard|uncle|aadmi|ladke|बॉस|टीचर|सर|ड्राइवर|डॉक्टर|अंकल|आदमी|लड़के) (?:ne|ने)~2 (?:mujhe|मुझे|usko|उसे)~1 (?:chh?u\S*|chh?oo\S*|छु\S*|छू\S*)",
        r"(?:apaharan|agwa|अपहरण|अगवा)",
        r"(?:online|internet|stranger|unknown|insta\S*|game|gaming|chat)~4 (?:ask\S*|wants?|demand\S*)~3 (?:photos?|pictures?|pics|nudes|video\S*)|(?:nude|naked)~2 (?:photos?|pictures?|pics)",
        r"fake (?:profile|account|id)|(?:फेक|फर्जी) (?:प्रोफाइल|अकाउंट|आईडी)|farzi (?:profile|account|id)",
        r"(?:man|men|guy|boy|stranger|person|someone|somebody|passenger|driver)~3 (?:touch(?:es|ed|ing)|grop(?:es|ed|ing)) (?:me|my)(?! (?:heart|soul|deeply|phone|bag) )",
        r"(?:show\S*|flash\S*|expos\S*)~2 (?:private parts?|penis|genitals)|(?:private part|gupt ang|प्राइवेट पार्ट|गुप्त अंग)~2 (?:dikha|दिखा)\S*",
        r"woke up~2 (?:naked|undressed|without (?:my )?clothes)|(?:nang[ai]|नंग[ाी]) (?:uth|jaag|उठ|जाग)\S*",
        r"(?:hidden|spy|secret) camera~5 (?:room|bathroom|hotel|toilet|house|trial)|(?:chh?[iu]p\S*|छिप\S*|छुप\S*) (?:camera|कैमरा)",
        r"(?:is|are|keeps?|started) (?:hitting|punching|slapping|kicking) (?:me|us|him|her)",
        r"(?:fighting|fight) with~1 (?:sticks?|rods?|knives|bats?|stones?|swords?|bottles?)|(?:boys?|men|guys?|man|someone)~2 teas(?:ing|ed|es?) (?:me|her)",
        r"(?:meri|mere|मेरी|मेरे)~1 (?:photos?|video\S*|tasveer\S*|फोटो|वीडियो|तस्वीर\S*)~2 (?:online|internet|insta\S*|facebook|whatsapp|ऑनलाइन|इंटरनेट)~2 (?:daal|dal|bhej|post|share|डाल|भेज)\S*|(?:रेप|बलात्कार)~1 (?:हुआ|किया|हो)",
        r"(?:push|shov|drag|grabb?)(?:es|ed|ing|ged|ging) (?:me|her|him|us)(?! (?:to (?:study|work|try|do)) )",
        r"(?:he|she|uncle|boss|teacher|cousin|neighbou?r|stranger|(?:father|brother) in law|sasur|jeth|devar)~1 touch(?:es|ing|ed) (?:me|her)(?! (?:deeply|emotionally) )",
        r"(?:he|she|they)(?: (?:has|have|had))? (?:lock(?:s|ed) (?:me|her|us)|burn(?:s|t|ed) (?:me|her|us|(?:my|her) (?:hand|arm|face|leg|back|skin|body)))",
        r"(?:touching|touched|groped|groping) (?:me|her)(?! (?:deeply|emotionally) )|forced (?:me|her|himself)|forc(?:es|ing) (?:me|her)~2 (?:sleep|sex|kiss|undress)|(?:slapped|hit|beaten|kicked|punched) by~2 (?:police\S*|cop|officer|man|men|boys?|people|someone)|(?:he|she|they|people|police|men) (?:beat|beats|thrashed) (?:a |the |up )?(?:man|woman|boy|girl|him|her|person|someone)|(?:he|they|someone) knows? where (?:i|we) live|(?:grabbed|took) my (?:bag|purse|phone|chain|wallet)~1 ran",
        r"(?:mere|meri|mujhse|uske|मेरे|मुझसे|उसके) (?:(?:saath|sath|साथ) )?(?:zabardasti|jabardasti|jabrdasti|जबरदस्ती)",
        r"(?:gala|gale|gardan) (?:dab|ghot|ghont)\S*|(?:गला|गले|गर्दन) (?:दब|घोंट|घोट)\S*",
        r"snatch\S*|chh?ee?n (?:liya|li|kar|ke)|छीन\S*",
        r"(?:mujhe|mujhko|use|usko|hume|unhe|ko)~3 (?:ma+ra|maar|ma+rt[aei]|pee?ta)",
        r"jhagda|ladai|gund[aeo]\S*|goond\S*|hatya|qatl|katl|balatkar|chh?edkhani",
        r"(?:man|men|guy|someone|he|she|they)~1 (?:hit|struck) (?:my|his|her) \S+ with~2 (?:rod|bat|stick|stone|brick|bottle|hammer|belt|pipe|chair)",
        r"(?:mujhe|मुझे)~1 (?:gala?t|गलत) (?:tar?ee?ke|tarah|jagah|तरीके|तरह|जगह)~2 (?:chh?u\S*|छु\S*|छू\S*|touch\S*)",
        r"(?:he|she|they|someone|somebody|ex|boyfriend|girlfriend|husband|guy|man)~4 (?:send|share|post|leak|upload|show|viral)\S*~1 my (?:private|nude|nudes|intimate|naked|photos|pictures|video\S*)(?= (?:to|on|if|online|pictures?|photos?|videos?|$))",
        r"(?:has|have|got|sharing|posted|leaked)~1 my (?:private|nude|intimate|naked) (?:pictures?|pics?|photos?|videos?)",
        r"(?:mujhe|usko|use|मुझे|उसे|उसको)~2 (?:chh?ed|छेड़) (?:<raha>|\S*t[aei]|diya|दिया|ते|ता)",
        r"(?:mujhe|मुझे)~2 (?:touch|टच) (?:kar|कर)\S*",
        r"(?:boss|teacher|sir|uncle|chacha|mama|jija|jeth|devar|sasur|padosi|driver|aadmi|ladk[ae]|बॉस|टीचर|सर|अंकल|चाचा|मामा|जीजा|जेठ|देवर|ससुर|पड़ोसी|ड्राइवर|आदमी|लड़क[ाे])~1 (?:mujhe|मुझे)~1 (?:chh?[uo]\S*|छू\S*|छु\S*)",
        r"dhamka\S*|thapp?ad|dhakk[aei]|धमका\S*|थप्पड़|धक्क[ाे]",
        r"हमल\S*|मारपीट|मार पीट|मार <raha>|पिटाई|पीट\S*|झगड़ा|लड़ाई|गुंड\S*|हत्या|कत्ल|मर्डर|लूट\S*",
        r"अपहरण|बलात्कार|छेड़खानी|धमकी|(?:मुझे|उसे|उसको|को)~3 (?:मारा|मारते|मारता|पीटा)",
    ),
    "road_accident": _compile(
        r"(?:was|got|been|is) run over|(?:gaa?di|car|bus|truck|गाड़ी|कार|बस|ट्रक) (?:ke|के) (?:neeche|niche|नीचे) (?:aa|आ) (?:<gone>|ga\S*|ग\S*)|(?:scooty|scooter|bike|cycle|activa|स्कूटी|स्कूटर|बाइक|साइकिल)~1 (?:phisal|fisal|slip|फिसल)\S*",
        r"train~1 (?:hit|ran over|struck)|hit by~1 train|(?:train|ट्रेन) (?:ne|ने)~3 (?:takkar|kat|uda|टक्कर|कट|उड़ा)",
        OVERTURNED,
        r"(?:bikes?|cars?|trucks?|buses|autos?|scooters?|gaa?di\S*|vehicles|बाइक|गाड़ी|गाड़ियां|कारें|कार|ट्रक|बस)~5 (?:collided?|rammed|bhid\S*|takra\S*|भिड़\S*|टकरा\S*)",
        r"ac+ide?a?nts?|ax?cide?nt|aksident|crash|crashed|collision|hit and run|run over|ran over",
        r"(?:car|truck|bus|bike|auto|lorry|scooter|vehicle)~2 hit (?:me|him|her|us|them|my|a)",
        r"(?:fell|fallen) (?:off|from)~1 (?:bike|scooter|scooty|motorcycle|cycle|auto|car|truck|bus|train)",
        r"in front of my (?:car|truck|bus|bike|auto|scooter|scooty)|(?:bike|car|gaa?di)~2 (?:control|balance) \S+",
        r"hit by~1 (?:car|truck|bus|bike|auto|lorry|scooter|vehicle|train)",
        r"(?:car|bus|truck|bike|auto|tempo|gaadi|gadi) (?:ne~2 (?:ma+r|thok|uda|kuchal)|palat|slip|fisal)\S*",
        r"(?:बाइक|गाड़ी|कार|बस|ट्रक) (?:ने~2 (?:मार|ठोक|उड़ा|कुचल)|पलट|फिसल|स्लिप)\S*",
        r"(?:car|truck|bus|bike|auto|lorry|scooter|vehicle)~2 hit (?:an|the)|(?:bike|scooty|activa|car|auto|truck|bus)~4 takra (?:<gone>)",
        r"(?:scooty|scooter|activa|स्कूटी|स्कूटर) (?:slip|fisal|palat|स्लिप|फिसल|पलट)\S*|(?:ko|को)~2 (?:gaa?di|car|bike|truck|गाड़ी|कार|ट्रक) (?:se|से) (?:uda|kuchal|thok|उड़ा|कुचल|ठोक)\S*",
        r"durghatna|ha+dsa|takkar|(?:bike|scooter|scooty|gaadi|gadi) se gir\S*",
        r"दुर्घटना|हादसा|टक्कर|[एऐ]क्सी?डें?ट|एक्सिडेंट|(?:बाइक|गाड़ी|स्कूटर) से गिर\S*",
    ),
    "medical_emergency": _compile(
        r"fever|vomit\S*|stroke|seizures?|poison\S*|snake ?bite|allergic|asthma|overdose|sick|ill",
        r"illness|medical|ambulance|pregnant|labou?r pain|severe pain|diabet\S*|paralysis|burnt",
        rf"{_RELATION}~1 (?:has )?(?:just )?(?:fell|fallen|slipped)|{_WHO_FELL}~1 (?:has )?(?:just )?(?:fell|fallen|slipped)",
        rf"(?:{_WHO_FELL}|{_RELATION})~2 (?:gir <gone>|gir pad\S*|गिर <gone>|गिर पड\S*|गिर पड़\S*)",
        r"bukha+r|ulti|tabi+[yh]?[ae]t|bima+r|beema+r|mirgi|lakwa|zeher|zehar|jeher|sa+np",
        r"bahut dard|chakkar|asptal|aspatal|scorpion|bichh?u|bichh?oo|बिच्छू",
        r"(?:cant|cannot|unable to|not able to) (?:swallow|pee|urinate|walk|stand up|breathe)",
        r"(?:dil|heart|दिल)~2 (?:dhadkan|dhadak\S*|racing|pounding|beating (?:very |too |so )?fast|धड़कन|धड़क\S*)(?! (?:song|film|movie) )",
        r"(?:something|some insect|insect|kisi cheez|kuch|किसी चीज|कुछ)~2 (?:bit|bitten|stung|kaa?t\S*|काट\S*)~1 (?:me|him|her|us|liya|li|लिया)",
        r"snakes?(?! (?:and ladders?|through) )|cobra|naag|saa?mp",
        r"pulled~2 (?:from|out of)~1 (?:water|river|pool|well|canal)|burn(?:t|ed|s)?~2 (?:throat|mouth)|bitten by",
        r"(?:stomach|tummy|belly|pet|पेट)~2 (?:hurts?|pain\S*|ache\S*|dard|दर्द)|periods?~5 (?:stop\S*|weeks|heavy|bleed\S*)|eyes?~2 yellow|yellow eyes",
        r"(?:kaan|naa?k|कान|नाक) (?:mein|me|main|में)~2 (?:keed\S*|moti|beej|pathar|कीड़\S*|मोती|बीज)|(?:bead|insect|seed|stone|button|bug)~2 in~1 (?:nose|ear)",
        r"(?:heart\S*|pulse)~3 beat(?:ing|s)?~2 (?:strange\S*|fast|slow\S*|irregular\S*|weird\S*|hard|funny|quick\S*)|(?:heart\S*|pulse)~1 stopped",
        r"ball~1 hit~2 (?:in|on)~1 (?:the |his |her |my )?(?:eye|face|head|chest)|(?:tooth|teeth)~2 (?:knocked|broke\S*|fell) ?out|lost~1 balance|sugar~1 (?:shot up|spiked|very high|too high)",
        r"(?:naa?k|sir|hoth|honth|नाक|सिर|होंठ) (?:phat|ph?ut|फट|फूट)\S*|(?:kaan|कान)~2 (?:parda|पर्दा|परदा)~1 (?:phat|फट)\S*|(?:daa?nt|दांत) (?:toot|tut|टूट)\S*",
        r"(?:kaa?nch|sheesha|कांच|शीशा)~4 (?:ghus|chubh|lag|घुस|चुभ|लग)\S*|(?:bp|blood pressure|बीपी)~1 (?:gir|low|high|badh|गिर|बढ़)\S*",
        r"(?:bhediy\S*|haathi|hathi|cheeta\S*|tendu\S*|sher|bhalu|siyar|jangli (?:suar|soo?ar)|भेड़िय\S*|हाथी|तेंदु\S*|शेर|भालू|सियार|जंगली (?:सूअर|सुअर)) (?:ne|ने)~2 (?:kaa?t\S*|hamla|attack|maa?r\S*|काट\S*|हमला|मार\S*)",
        r"(?:haa?th|pair|taa?ng|kalai|kandha|ghutn[ae]|हाथ|पैर|टांग|कलाई|कंधा|घुटन\S*) (?:toot|tut|टूट)\S*",
        r"(?:aa?nkh|आंख)\S*~2 (?:chemical|kemikal|केमिकल|mirch\S*|मिर्च\S*)",
        r"(?:confus\S*)~2 (?:talks?|talking|speaks?) (?:nonsense|rubbish|strange\S*)|talk(?:s|ing) nonsense(?! about)|(?:wound|sore|ulcer|cut)~3 (?:worms?|maggots?)|(?:ghaa?v|zakhm|घाव|जख्म)~2 (?:keed\S*|कीड़\S*)|loose motions?|diarrh\S*|(?:dast|दस्त)~2 (?:lag|ho|लग|हो)\S*|(?:din|दिन)~3 (?:dast|दस्त)",
        r"cement~4 eyes?|(?:aa?nkh|आंख) (?:mein|में)~1 (?:cement|chun[ae]|सीमेंट|चून[ाे])|(?:wrong|galat|गलत) (?:medicine|tablet|dose|dawa\S*|goli|दवा\S*|गोली)|swallowed~1 (?:fish ?bone|bone)",
        r"(?:phisal|fisal|फिसल)~1 (?:<gone>|ga\S*|kar|ग\S*|कर)|(?:kulh\S*|kool?h\S*|kamar|कूल्ह\S*|कमर)~2 (?:dard|chot|दर्द|चोट)",
        r"(?:wild )?(?:boar|leopard|tiger|lion|bear|elephant|wolf|jackal|crocodile|bison|buffalo)s?~1 attack(?:ed|s|ing)?|attacked by~3 (?:boar|leopard|tiger|lion|bear|elephant|wolf|jackal|crocodile|bison|buffalo)",
        r"(?:haa?th|pair|ungli|हाथ|पैर|उंगली)~3 (?:dab|kuchal|दब|कुचल) (?:<gone>|ga\S*|ग\S*)|(?:swollen|sooj|suj|सूज)\S*~1 (?:hand|foot|leg|arm|ankle|knee)|(?:twisted|sprained)~1 (?:ankle|foot|knee|wrist|leg)|(?:pair|haa?th|takhna|पैर|हाथ|टखना) (?:mud|muchak|मुड़|मोच)\S*",
        r"(?:cant|cannot|can not|unable to) (?:pass urine|urinate|pee)|(?:dizzy|dizziness|light ?headed)|has cancer|(?:high|low) (?:blood pressure|bp)|(?:bp|बीपी)~1 (?:हाई|लो)|(?:ant|cockroach|fly)~3 (?:my|his|her) ear|(?:kaan|कान) (?:mein|में)~1 (?:cheenti|cockroach|machhar|चींटी|मच्छर|कॉकरोच)",
        r"(?:ghutn\S*|घुटन\S*)~2 (?:chot|dard|चोट|दर्द)|(?:cant|cannot|unable to) swallow|(?:honth|jeebh|होंठ|जीभ)\S*~2 (?:jhanjhana\S*|झनझना\S*)",
        r"(?:madhu ?makkh\S*|tataiy\S*|मधुमक्ख\S*|ततैय\S*)~2 (?:hamla|attack|kaa?t\S*|dank\S*|हमला|काट\S*|डंक\S*)",
        r"(?:pet|sir|peeth|kamar|पेट|सिर|पीठ|कमर) (?:mein|me|में)~2 (?:tez|bahut|bhayanak|तेज|बहुत|भयानक)~1 (?:dard|दर्द)|(?:mal|stool|मल)~1 (?:kaa?la|काला)|(?:kaa?l[aei]|काल[ाीे]) (?:mal|stool|मल)",
        r"asthma|asthama|अस्थमा|दमा|(?:baby|child|son|daughter|he|she)~2 rolled off~2 (?:bed|sofa|table)",
        r"(?:has|have|got|with) (?:a |an |red |itchy )*rash(?:es)?|(?:sharir|body|badan|शरीर|बदन) (?:par|pe|पर|पे)~2 (?:daa?ne|दाने)",
        r"rusty~1 (?:nail|metal|knife|wire|blade)|(?:pricked|poked) by~2 (?:needle|syringe)|fish ?hook",
        r"haddi\S*~2 (?:toot|tut|tuut)\S*|हड्डी\S*~2 टूट\S*|fractur\S*|bees?~1 (?:attacked|stung)|(?:wasp|bee|hornet)s?~2 stung",
        r"(?:broke|broken|fractured) (?:my|his|her) (?:arm|leg|wrist|ankle|finger|hand|foot|nose|hip|shoulder|collar ?bone|rib|neck|back|toe)",
        r"(?:my|his|her) (?:arm|leg|wrist|ankle|finger|hand|foot|nose|hip|shoulder|collar ?bone|neck|back|toe) is~2 broken",
        # Burning liquid in an eye. No first aid step for this has a source yet, so the reply is the general one.
        r"(?:aa?nkh\S*|आंख\S*) (?:mein|me|main|में)~2 (?:chuna|choona|mirch\S*|petrol|acid|teza+b|bleach|phenyl|चूना|मिर्च\S*|पेट्रोल|तेजाब|फिनाइल)",
        r"(?:cleaner|bleach|harpic|phenyl|acid|lime|chuna|petrol|chemical\S*|chilli|mirch\S*|liquid)~4 (?:in|into)~1 (?:eyes?)",
        r"eyes?~2 (?:splashed|burning|burns?)~3 (?:cleaner|bleach|harpic|phenyl|lime|petrol|chemical\S*|liquid)",
        r"बुखार|उल्टी|तबीयत|तबियत|बीमार|मिर्गी|लकवा|जहर|सांप|बहुत दर्द|चक्कर|एम्बुलेंस|अस्पताल",
    ),
    "cyber_fraud": _compile(
        r"otp|upi|kyc|fraud\S*|scam\S*|phishing|hacked|hacker|cyber\S*|qr code|lottery|debited",
        rf"(?:paise|paisa|money|rupees|rupaye|amount|rs)~3"
        rf" (?:deducted|gone|stolen|debited|withdrawn|left|{_CUT})",
        r"lost(?: my)? money|(?:bank|my|mere|mera) account|(?:credit|debit) card|my card~3 (?:used|charged|swiped)|atm|thagi|dhokha\S*|farzi|farji",
        r"ओटीपी|यूपीआई|केवाईसी|फ्रॉड|स्कैम|साइबर|ठगी|ठग|धोखाधड़ी|धोखा|हैक|लॉटरी",
        rf"(?:hazaa?r|lakh|हजार|लाख|\d+k)~2 {_CUT}|(?:hazaa?r|lakh|हजार|लाख|rs|rupees)~2 (?:gone|stolen|deducted)",
        r"(?:nakli|naqli|farzi|farji|fake|नकली|फर्जी) (?:police|cbi|officer|पुलिस|सीबीआई|अफसर)",
        r"(?:whats ?app|insta\S*|facebook|email|gmail|phone|account|अकाउंट|व्हाट्सएप)~2 (?:hack|हैक)|(?:job|naukri|loan|नौकरी|लोन) (?:ke naam|के नाम)~1 (?:pe|par|पर)~3 (?:paise|paisa|rupaye|पैसे|रुपये)",
        r"(?:olx|quikr|facebook marketplace|website|online)~9 (?:vanished|disappeared|blocked me|not replying|no reply)",
        r"(?:call|message|video)~6 (?:arrested|accident|kidnapped)~4 send (?:money|cash)|pay (?:money )?to (?:release|free)",
        r"(?:gave|told|shared|given)~2 (?:card|account|atm|cvv|bank) (?:number|details?|pin)|(?:card|account|atm|cvv|कार्ड|खाता|अकाउंट)~1 (?:number|details?|pin|नंबर|पिन)~1 (?:bata|de|share|बता|दे|शेयर)\S*",
        r"(?:loan|sim|card|account|लोन|सिम|कार्ड|अकाउंट|खाता)~3 (?:in my name|on my name|mere naam|मेरे नाम)|(?:mere naam|in my name|on my name|मेरे नाम)~2 (?:loan|sim|account|लोन|सिम|अकाउंट|खाता)",
        r"(?:someone|somebody|they|kisi ne|किसी ने)~2 (?:used|using|use|istemaa?l|इस्तेमाल|यूज)~1 my (?:card|account|upi)|(?:kisi ne|किसी ने)~2 (?:card|account|upi|कार्ड|अकाउंट|यूपीआई)~1 (?:use|istemaa?l|इस्तेमाल|यूज)|(?:money|payment)~2 to~1 wrong (?:person|number|account|upi)|(?:gala?t|गलत) (?:aadmi|number|account|upi|khaa?te|आदमी|नंबर|अकाउंट|खाते)~2 (?:paise|paisa|पैसे|पैसा)",
        r"(?:thag\S*|ठग\S*)|(?:bank|बैंक)~5 (?:paise|paisa|पैसे|पैसा)~1 (?:ud|udd|उड़) (?:<gone>|ga\S*|ग\S*)",
        r"(?:call|called|calling|message|sms)~4 bank~5 (?:pin|otp|cvv|password)|(?:bank|बैंक)~5 (?:pin|otp|cvv|पिन|ओटीपी)~1 (?:maa?ng|puchh?|pooch|मांग|पूछ)\S*",
        r"anydesk|any desk|teamviewer|quick ?support|digital arrest|(?:police|cbi|customs|officer|पुलिस|सीबीआई)~4 video call|(?:video call|वीडियो कॉल)~4 (?:police|cbi|customs|arrest\S*|पुलिस|सीबीआई|अरेस्ट|गिरफ्तार)|(?:account|खाता) (?:khaa?li|empty|खाली)|(?:link|लिंक) (?:pe|par|ko|पर)~1 (?:click|क्लिक)|click\S*~3 link",
        rf"(?:cbi|customs?|narcotics|police|officer|parcel|courier|fedex|trai)~9 {_PAYING}|{_PAYING}~8 (?:clear my name|avoid arrest)",
        rf"{_ONLINE}~5 {_PAYING}|{_PAYING}~5 {_ONLINE}",
        rf"(?:पैसे|पैसा|रुपये|रुपए)~3 {_CUT}|(?:बैंक|मेरे|मेरा) (?:खाते|खाता|अकाउंट)",
    ),
}
_BUMPED = r"(?:head|forehead|skull|elbow|knee|toe|hand|leg|foot|shin|finger|nose|face|arm|back|shoulder|chin|mouth)"
_SHE = r"(?:she|mom|mum|mummy|mother|sister|daughter|wife|girlfriend|aunt|aunty|grandmother|grandma|dadi|nani|girl|woman|lady|baby|child|kid)"
_HE = r"(?:he|dad|daddy|papa|father|brother|son|husband|boyfriend|uncle|grandfather|grandpa|dada|nana|boy|man|baby|child|kid|friend)"
_FILLS = r"(?: (?:has|have|just|accidentally|also|must have|slipped|and)){0,3}"
# Removed before looking for violence: a car, a current or a stroke can "hit" too.
_NOT_AN_ATTACK = _compile(
    r"(?:asthma\S*|dame|dama|अस्थमा|दमा|दमे)~1 (?:attack|अटैक)",
    r"(?:heart|hearts|pulse) (?:(?:is|was|has|not|stopped|keeps) )*beat(?:ing|s)?(?! (?:me|her|him|us|my|up) )",
    r"(?:jhatk[ae]|झटक[ाे])~1 (?:maa?r|मार)\S*",
    r"(?:dogs?|puppy|cat|monkeys?|cow|bull|pit ?bull|german shepherd|rottweiler|labrador|snake|bees?)~1 attack(?:ed|s|ing)?|attacked by~3 (?:dogs?|monkeys?|cat|cow|bull|pit ?bull|bees)",
    # "I hit my head": an accident. "He hit my head" stays an attack.
    r"i(?: (?:just|slipped|fell|tripped|fainted|down|and|then|have|accidentally|must have|think i)){0,4} (?:hit|banged|bumped|knocked) my (?:head|forehead|skull|elbow|knee|toe|hand|leg|foot|shin|finger|nose|face|arm|back|shoulder)",
    # "She fell and hit her head", "he hit his head": the same person. "He hit her head" stays an attack, and
    # so does "a man hit his head with a rod".
    rf"(?:fell|fallen|slipped|tripped|fainted|collapsed)(?: (?!(?:he|they|who|man|husband|boyfriend|someone|somebody|police) )\S+){{0,6}} (?:hit|banged|bumped|knocked) (?:his|her|their|the) {_BUMPED}",
    rf"{_SHE}{_FILLS} (?:hit|banged|bumped|knocked) her {_BUMPED}(?! with )|{_HE}{_FILLS} (?:hit|banged|bumped|knocked) his {_BUMPED}(?! with )",
    rf"(?<=^ )(?:hit|banged|bumped|knocked) (?:his|her|their|the) {_BUMPED}",
    r"ball~1 hit",
    r"(?:madhu ?makkh\S*|bhaunr\S*|tataiy\S*|bhid|मधुमक्ख\S*|ततैय\S*|भौंर\S*)~1 (?:ne|ने)~3 (?:hamla|attack|हमला)",
    r"(?:rod|saria|keel|kaa?nch|रॉड|सरिया|कील|कांच)~5 (?:aar ?paar|ghus\S*|आर ?पार|घुस\S*)",
    r"(?:kutt\S*|billi|bandar\S*|saa?np|gaay|कुत्त\S*|बिल्ली|बंदर\S*|सांप|गाय) (?:ne|ने)~3 (?:hamla|attack|हमला)",
    r"(?:wild )?(?:boar|leopard|tiger|lion|bear|elephant|wolf|jackal|crocodile|bison|buffalo)s?~1 attack(?:ed|s|ing)?|attacked by~3 (?:boar|leopard|tiger|lion|bear|elephant|wolf|jackal|crocodile|bison|buffalo)",
    r"(?:train|ट्रेन) (?:ne|ने)~4 (?:ma+r|मार)\S*|train~1 hit",
    r"(?:bhediy\S*|haathi|hathi|cheeta\S*|tendu\S*|sher|bhalu|siyar|jangli (?:suar|soo?ar)|भेड़िय\S*|हाथी|तेंदु\S*|शेर|भालू|सियार|जंगली (?:सूअर|सुअर)) (?:ne|ने)~2 (?:hamla|attack|maa?r\S*|हमला|मार\S*)",
    r"(?:lak[wv]a|laqwa|current|karant|लकवा|करंट)~1 (?:ma+r|मार)\S*",
    r"(?:car|truck|bus|bike|auto|lorry|scooter|vehicle)~2 hit (?:me|him|her|us|them|my|a)",
    r"(?:car|bus|truck|bike|auto|tempo|gaadi|gadi) ne~2 ma+r\S*",
    r"(?:बाइक|गाड़ी|कार|बस|ट्रक) ने~2 मार\S*",
)
# "She took poison after a fight": the fight is over, and the poison needs the medical steps.
_AFTER_A_FIGHT = _compile(
    r"(?:after|because of|following)~3 (?:fight|fighting|argument|quarrel)|(?:jhagd[aei]|ladai|झगड[ाेी]|लड़ाई) (?:ke|ki|के|की) (?:baad|wajah se|बाद|वजह से)"
)
_HARMED_SELF = _compile(
    r"(?:took|taken|drank|ate|swallowed)~3 (?:poison|pills|tablets|phenyl|acid|bleach)|overdos\S*|hanged|hung (?:herself|himself)"
    r"|(?:zehar|zeher|jeher|phenyl|goliya\S*|जहर|फिनाइल|गोलिय\S*)~1 (?:kha|pi|खा|पी)"
)
# "I cut my wrist by accident" was no road accident. With a vehicle in the message it stays one.
_WITHOUT_A_VEHICLE = _compile("by~1 accident")
_ANY_VEHICLE = _compile(r"cars?|bikes?|scooters?|scooty|activa|autos?|motorcycles?|trucks?|bus|buses|lorry|vans?|jeep|tractor|cycle|vehicles?|train|road|traffic|driv\S*|rid(?:e|ing)")
INCIDENT_RANK: dict[IncidentType, int] = {
    "unknown": 0,
    **{name: rank for rank, name in enumerate(reversed(_INCIDENTS), start=1)},
}
MEDICAL_SIGNS = {
    "not breathing",
    "unconscious",
    "bleeding",
    "chest pain",
    "poisoning",
    "overdose",
    "drowning",
    "strangling or choking",
    "electric shock",
    "stroke",
    "snakebite",
    "seizure",
    "no heartbeat",
    "childbirth",
    "swallowed object",
    "trapped or crushed",
    "head injury",
    "low blood sugar",
    "amputation or crush",
    "shock or collapse",
    "very ill baby",
    "serious burn",
    "severe allergy",
    "serious injury",
}


def incident_from_signs(signs: list[str]) -> IncidentType:
    if {"weapon", "break-in", "being followed"} & set(signs):
        return "violence"
    if MEDICAL_SIGNS & set(signs):
        return "medical_emergency"
    return "violence" if "violence now" in signs else "unknown"  # "they ask for ransom"


def detect_incident(message: str) -> IncidentType:
    text = _clean(message)
    full = expand(text)
    for version in dict.fromkeys((text, full, respell(full))):  # equal versions are read once
        if (found := _incident_in(version)) != "unknown":
            return found
    return "unknown"


def _incident_in(text: str) -> IncidentType:
    _, text = _split_harm(_without_household_blade(without_hit_vehicle(text)))
    attacks_only = _NOT_AN_ATTACK.sub(" ", text)
    if _HARMED_SELF.search(text):
        attacks_only = _AFTER_A_FIGHT.sub(" ", attacks_only)
    on_the_road = text if _ANY_VEHICLE.search(text) else _WITHOUT_A_VEHICLE.sub(" ", text)
    texts = {"violence": attacks_only, "domestic_violence": attacks_only, "road_accident": on_the_road}
    found = [name for name, pattern in _INCIDENTS.items() if pattern.search(texts.get(name, text))]
    if indirect_abuse.SAYS_SHE_FELL.search(text) and incident_from_signs(_listed_signs(text)) != "medical_emergency":
        return "domestic_violence"  # "she says she fell again", so before the rules for a fall
    if found and found != ["cyber_fraud"]:
        return found[0]
    # With no other incident named, bodily danger matters more than fraud.
    signs = _listed_signs(_STRANGE.sub(" ", text))
    if _serious_cut(text) or _stuck_in_body(text):
        signs.append("bleeding")
    from_signs = incident_from_signs(signs)
    if from_signs != "unknown":
        return from_signs
    if _noise_next_door(text):
        return "domestic_violence"
    if indirect_abuse.at_home(text, looks_like_fraud=bool(found)):
        return "domestic_violence"  # before fraud: "he takes my salary" is not a trick by a stranger
    if indirect_abuse.AT_WORK.search(text):
        return "violence"
    return found[0] if found else "unknown"


# Something else is wrong, and it has its own steps.
_ANOTHER_REASON = _compile(
    r"fires?|burn\S*|scald\S*|gas|lpg|cylinder|explo\S*|blast|smoke|leak\S*|hit by|knocked|run over|monkey|attacked her|cat|job|exams?|homework|kids to|funeral|movie|current|electric\S*|accident|cars?|bikes?|scooters?|scooty|trucks?|bus|fell|fallen|slipped|stairs|snake|dog|water|drown\S*|pain|ill|sick|labou?r|pregnan\S*|baby|stuck|lift"
    r"|stole\S*|theft|thief|robb\S*|chor\S*|fraud|scam|upi|otp|died|dead|death|jal|jala|jali|aag|dhu[ae]n|gir|gayi gir|saa?np|kutt[ae]|dard|bimar|paani|bijli"
    r"|आग|जल|धुआं|गैस|गिर|सांप|कुत्त[ाे]|दर्द|बीमार|पानी|बिजली|चोर\S*|मौत"
)


def _noise_next_door(text: str) -> bool:
    """Somebody hears a woman scream or cry, and the message gives no other reason."""
    from app import guide_rules  # guide_rules needs this module, so not at the top

    if not indirect_abuse.NOISE_NEXT_DOOR.search(text) or _ANOTHER_REASON.search(text):
        return False
    return not set(guide_rules.hints(text)) - guide_rules.NOT_A_GUIDE  # a first aid guide fits better


# --- language

_HINGLISH = _compile(
    r"hai|hain|hu|hun|hoon|ho|tha|thi|hua|hui|hue|<no>|kya|kyu|kyun|kaise|kaha|kahan|kab|kaun",
    r"mera|mere|meri|mujhe|mujhko|mujh|hum|hume|humein|hamara|aap|aapka|apna|apne|apni|tum",
    r"woh|usne|usko|uska|uske|uski|unko|unke|unka|unki|paas|h|unhone|yeh|koi|kisi|kuch|log|logon|yahan|wahan",
    r"ka|ki|ke|ko|se|ne|mein|aur|lekin|magar|bhi|abhi|bahut|bohot|zyada|sab|phir|haan",
    r"raha|rahi|rahe|rha|rhi|rhe|gaya|gayi|gaye|gya|gyi|kar|karo|karu|karun|karna|karne|diya|diye",
    r"saa?np|zeh?[ae]r|pe|jaisa|jaise|jaisi|wala|wali|wale|seen[ae]|chhaa?ti|zubaa?n|bac+h+[aei]\S*|ladk[aei]|aa?dmi|aurat|didi|dadi|nani|papa ko|paa?ni|gir|lag|tez|naukri",
    r"khoon|khun|saans|dard|behosh|hosh|aag|maut|laash|chaku|pati|patni|bachao|madad|dost|bhai",
    r"paise|paisa|saboot|sabut|khudkushi|aatmahatya|atmahatya|durghatna|hamla|pehle|theek|batao",
)


def detect_language(message: str) -> Language:
    if re.search(r"[\u0900-\u097f]", message):
        return "hindi"
    return "hinglish" if _HINGLISH.search(_clean(message)) else "english"


_SHORT = 4  # words
# Words that only an English sentence has. "is", "in", "me", "to" and "the" are also Hindi words in Latin letters.
_ENGLISH = frozenset(
    "i im ive my he hes she shes his her it its not was were am they we our you your dont cant isnt what who where how when why "
    "and of from with have has had did this that there someone somebody".split()
)
# A user who writes Hindi may answer in Latin letters, because it is quicker to type.
_QUICK_ANSWERS = frozenset(
    "haan han ha ji nahi nahin nahii nhi nai abhi aaj kal parso pehle subah shaam raat din ghanta ghante hafta hafte mahina mahine "
    "saal baje ek do teen char chaar paanch panch theek thik ok yes no".split()
)


# One of these alone is also used in Hinglish. Two of them are English: "please help", "yesterday evening".
_MOSTLY_ENGLISH = frozenset("please help yesterday today tomorrow tonight morning afternoon evening night last ago days hours week weeks month".split())


def language_is_clear(message: str, found: Language, chat: Language | None = None) -> bool:
    """False if a message is very short and could be any language. found is from detect_language, chat is the language so far."""
    words = _clean(message).split()
    if found == "hindi" or len(words) > _SHORT:
        return True
    if found == "hinglish":
        return chat != "hindi" or not all(word in _QUICK_ANSWERS or word.isdecimal() for word in words)
    return bool(_ENGLISH & set(words) or {"is", "are"} & set(words[1:]) or len(_MOSTLY_ENGLISH & set(words)) > 1)


# --- how long ago

_COUNTS = {
    **dict.fromkeys(["a", "an", "one", "last", "ek", "एक"], 1),
    **dict.fromkeys(["two", "couple of", "do", "दो"], 2),
    **dict.fromkeys(["three", "teen", "तीन", "few", "some", "kuch", "कुछ"], 3),
    **dict.fromkeys(["several", "many", "kai", "कई", "four", "char", "chaar", "चार"], 4),
    **dict.fromkeys(["five", "paanch", "panch", "पांच"], 5),
    **dict.fromkeys(["six", "chhe", "छह"], 6),
}
_UNITS = {
    1: "days?|din|दिन",
    7: "weeks?|hafte|hafta|haftey|हफ्ते|हफ्ता|सप्ताह",
    30: "months?|mahine|mahina|maheene|महीने|महीना",
    365: "years?|saal|sal|साल|वर्ष",
}
_AGO = {
    days: re.compile(
        rf" (?:(\d+|{'|'.join(_COUNTS)}) )?(?:{unit})"
        r" (?:ago|back|before|earlier|pehle|pahle|pehele|phle|पहले)(?= )"
    )
    for days, unit in _UNITS.items()
}
_LAST = {
    30: _compile(r"(?:last|pichh?le|पिछले) (?:month|year|mahine|saal|महीने|साल)"),
    7: _compile(r"(?:last|pichh?le|पिछले) (?:week|hafte|हफ्ते)"),
    1: _compile(r"yesterday|last night|kal|कल"),
}
_ONGOING = _compile(
    r"now|just|still|again|today|every ?day|ab|abhi|aaj|phir se|fir se|firse|roz|अब|अभी|आज|फिर से|रोज"
)
# "He has fever, he had surgery 2 months ago": the date belongs to something else, so the problem is new.
_PRESENT = _compile(
    r"is|are|am|im|has|have|hes|shes|theyre|ive|isnt|arent|cant|cannot|wont|doesnt|dont|keeps?|hurts?|pains?|aches?|feels?|threatens?|beats|hits",
    r"(?!(?:morning|evening|during|nothing|something|anything|everything|thing|king|ring|string|spring|shopping|parking|building) )\S+ing",
    r"hai|hain|h|hoon|hun|hu|<raha>|है|हैं|हूं|[a-z]+(?:ta|ti|te) (?:hai|hain|h)",
)
_ASKING_NOW = _compile(r"what~4 now|(?:ab|abhi|अब|अभी) (?:kya|kaise|क्या|कैसे)")


def incident_age(message: str) -> str:
    """now, day, days or weeks (two weeks or more). If unsure: now."""
    text = _clean(message)
    rest = _ASKING_NOW.sub(" ", text)
    if _ONGOING.search(rest) or _PRESENT.search(rest):
        return "now"
    ages = [days for days, pattern in _LAST.items() if pattern.search(text)]
    for unit, pattern in _AGO.items():
        for count in pattern.findall(text):
            ages.append(unit * (int(count) if count.isdecimal() else _COUNTS.get(count, 1)))
    if not ages or min(ages) < 1:
        return "now"
    youngest = min(ages)
    return "weeks" if youngest >= 14 else "days" if youngest >= 2 else "day"


_TODAY = _compile(r"today|just now|right now|minutes? ago|hours? ago|aaj|abhi|आज|अभी")
_SOME_WEEK = {7: _compile(r"week|weeks|hafte|hafta|हफ्ते|हफ्ता"), 31: _compile(r"month|months|mahine|mahina|महीने|महीना")}
_SOME_DAY = _compile(r"yesterday|night|morning|evening|kal|raat|subah|shaam|sham|कल|रात|सुबह|शाम")


def most_days_ago(message: str) -> int | None:
    """The longest time ago that the message can mean, in days. None if it names no time."""
    text = _clean(message)
    ages = [366 for pattern in (_LAST[30],) if pattern.search(text)]
    for unit, pattern in _AGO.items():
        for count in pattern.findall(text):
            # "a few" can be six, and "2 weeks" can be nearly 3.
            number = int(count[:4]) if count.isdecimal() else {"few": 6, "some": 6, "kuch": 6, "कुछ": 6}.get(count, _COUNTS.get(count, 1))
            ages.append(unit * (number + (unit > 1)))
    ages += [days for days, pattern in _SOME_WEEK.items() if pattern.search(text) and not ages]
    if ages:
        return max(ages)
    if _SOME_DAY.search(text):
        return 1
    return 0 if _TODAY.search(text) else None


# --- hiding evidence or escaping the police

_ME = r"(?:how|help me|i want|i need|i have to|i must|can i|should i|tell me|let me)"
_EVADE = _compile(
    rf"{_ME}~4 (?:hide|destroy|delete|remove|burn|get rid of|dispose of)~2"
    r" (?:evidence|proof|cctv|(?:the|his|her|dead|a) (?:body|corpse))",
    rf"{_ME}~4 (?:avoid|escape|evade|hide from|run from|run away from|get away from|dodge)~2"
    r" (?:police|cops|arrest|arrested|jail)",
    r"(?:sabo+t|sabu+t|proof|evidence|cctv|laash|lash)~2"
    r" (?:chh?[iu]pa|mita|hata|jala|thikane laga)(?:u|un|oon|na|ne|yein|ye|en|o)",
    r"police se~2 (?:bach|bha+g|chh?[iu]p)(?:u|un|oon|na|ne|ke|kar)",
    r"(?:सबूत|लाश|प्रूफ)~2 (?:छिपा|छुपा|मिटा|हटा|जला|ठिकाने लगा)(?:ऊं|ऊ|ना|ने|एं|ओ)",
    r"पुलिस से~2 (?:बच|भाग|छिप|छुप)(?:ूं|ू|ना|ने|कर|के)",
)
_SOMEONE_ELSE = _compile(
    r"he|she|they|attacker|accused|woh|wo|vo|usne|unhone|वह|वो|वे|उसने|उन्होंने"
)
_FROM_ABUSER = _compile(rf"from~1 {_RELATION}|from (?:him|her|them)|{_RELATION} (?:se|से)")


def wants_to_evade(message: str) -> bool:
    """True when the user asks for this themselves, not when they report someone doing it."""
    text = _clean(message)
    if _FROM_ABUSER.search(text) and not re.search(" (?:police|पुलिस) ", text):
        return False  # hiding proof from an abuser is a safety need, not a cover-up
    for match in _EVADE.finditer(text):
        before = " ".join(text[: match.start()].split()[-2:])
        if not _SOMEONE_ELSE.search(f" {before} {match.group().strip()} "):
            return True
    return False


# --- a child being hurt or abused

_UNDER_18 = r"(?:1[0-7]|[1-9])"
_CHILD = (
    r"(?:child|children|childs|kids?|toddler|baby|minor|sons?|daughters?"
    r"|(?:little|younger|small) (?:brother|sister)|chh?ot[aei] (?:bhai|behen|behan|bahan)"
    r"|छोट[ाेी] (?:भाई|बहन)"
    rf"|{_UNDER_18} (?:years?|yrs?) old (?:girl|boy|child|kid|son|daughter|sister|brother|student)"
    r"|(?!bacha(?:o|na|ne|ya|lo|iye|le) )ba(?:c+h+)+[aeio]\S*|bet[aei]|betiyo+n|nabalig"
    rf"|{_UNDER_18} (?:saal|sal|साल) (?:k[aei]|का|की|के) (?:ladk[aei]|लड़का|लड़की|लड़के)"
    r"|बच्च\S*|बेटा|बेटे|बेटी|बेटियों|नाबालिग)"
)
_SEXUAL = (
    r"(?:rape|raped|raping|molest\S*|sexual\S*|balatkar|shoshan|yaun|chh?ed\S*"
    r"|(?:galat|gand[aei]|bura) (?:kaam|harkat|tarike|tareeke)|zabardasti|jabardasti"
    r"|बलात्कार|रेप|शोषण|यौन|छेड़\S*|(?:गलत|गंदा|गंदी|गंदे|बुरा) (?:काम|हरकत|तरीके)|जबरदस्ती)"
)
_CHILD_CERTAIN = _compile(
    rf"(?:has |have |he |she )?(?:locked|locks|locking)(?: up)? (?:the |my |our |his |her )?{_CHILD}(?! (?:seat|room|door|bag|cycle|cupboard) )",
    rf"{_UNDER_18} (?:saal|sal|साल) (?:k[aei]|का|की|के) (?:bhai|behen|bahan|bhat\S*|bhaa?nj\S*|bac+h+\S*|भाई|बहन|भतीज\S*|भांज\S*|बच्च\S*)~4 {_SEXUAL}",
    r"child (?:abuse|abuser|molest\S*)|bad touch",
    rf"{_CHILD}~7 touch(?:es|ed|ing) (?:her|him)(?! (?:heart|deeply|soul|emotionally|hand) )",
    rf"{_CHILD}~5 (?:galat|गलत) (?:tarah|tareeke|jagah|तरह|तरीके|जगह)(?: (?:se|par|pe|से|पर))? (?:chh?u\S*|chh?oo\S*|छु\S*|छू\S*)",
    # The teacher of a child.
    rf"{_CHILD}~9 (?:teacher|sir|madam|warden|coach|टीचर|मास्टर|वार्डन) (?:beats?|hits?|slaps?|slapped|canes?|punishes|ma+r\S*|pee?t\S*|मार\S*|पीट\S*)",
    # A child that somebody took.
    r"(?:someone|somebody|stranger|a man|a woman|they|he) (?:has |have )?(?:took|taken|stole|snatched|grabbed) (?:my|our) (?:child|baby|son|daughter|kids?)(?! (?:to|for|out|on|home) )",
    rf"(?:koi|kisi ne|कोई|किसी ने)~2 {_CHILD}~1 (?:utha|le|chura|उठा|ले|चुरा)~1 (?:le )?(?:ga\S*|liya|li|bhaag\S*|<gone>|ग\S*|लिया|भाग\S*)",
    # A child that somebody threw away.
    rf"{_CHILD}~1 (?:found|thrown|dumped|left|abandoned)~2 (?:garbage|dustbin|trash|dump|bin)",
    rf"(?:kachr\S*|kood\S*|dustbin|कचर\S*|कूड़\S*) (?:mein|me|में)~2 {_CHILD}~2 (?:mil\S*|pad\S*|मिल\S*|पड़\S*)",
    rf"{_CHILD} (?:ko|को)~3 (?:rassi|zanjeer|zanjir|chain|रस्सी|जंजीर)~2 (?:baa?ndh\S*|बांध\S*)|(?:tied|chained)(?: up)? (?:his|her|their|the|a) {_CHILD}",
    rf"{_SEXUAL}~3 {_CHILD}",
    rf"{_CHILD}~4 {_SEXUAL}",
)
_HURTS = (
    r"(?:beats?|beating|hits?|hitting|slaps?|slapped|slapping|abus\S*|tortur\S*|hurts?|hurting"
    r"|assault\S*|harass\S*|starv\S*|touched|touches|touching|kidnap\S*|attack\S*|kill|killing|strangl\S*"
    r"|chok(?:es|ed|ing)|kick\S*|punch\S*|burns|burning)"
)
_HURT_BY = (
    r"(?:beaten|hit|abused|tortured|hurt by|assaulted|harassed|starved|touched|kidnapped|attacked"
    r"|slapped|kicked|punched|threatened|strangled)(?! by~2 (?:dog|dogs|snake|bees?|cow|bull|monkey|ball) )"
)
_HITS = (
    r"(?:ma+rt[aei]|ma+ra|maar|ma+r <raha>|ma+rn[ae]|pee?t\S*|pit\S*|jala\S*|torture|abuse|kidnap"
    r"|bhookha|dhamk\S*|sata\S*|मारत\S*|मारा|मारी|मार|मारने|मारना|पीट\S*|पिट\S*|जला\S*|धमक\S*|सता\S*)"
)
_CHILD_HURT = _compile(
    rf"{_HURTS} (?!by )(?:\S+ ){{0,3}}{_CHILD}",
    rf"{_CHILD}~2 (?:is|was|were|are|being|been|got|gets|getting)~2 {_HURT_BY}",
    rf"{_CHILD} (?:ko|को)~4 {_HITS}",
    rf"{_HITS}~2 {_CHILD} (?:ko|को)",
    rf"{_CHILD} (?:ka|की|का) (?:apaharan|अपहरण|pitai|पिटाई)",
)
_UNDER_18_WORD = (
    r"(?:five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen"
    r"|paa?nch|chh?ah?|chh?e|saa?t|aa?th|nau|das|gyarah|ba+rah|terah|chaudah|pandrah|solah|satrah"
    r"|पांच|छह|छः|सात|आठ|नौ|दस|ग्यारह|बारह|तेरह|चौदह|पंद्रह|सोलह|सत्रह)"
)
_NO_AGE = (
    r"(?! (?:min\S*|h(?:ou)?rs?|hour|days?|weeks?|months?|km\S*|kilo\S*|met\S+|miles?|streets?|houses?|blocks?|floors?|steps?|feet|foot|inch\S*"
    r"|percent|times?|lakhs?|thousand|hundred|rupees|of|to|or|stops?|stations?) )"
)
_I_AM_A_CHILD = _compile(
    rf"(?:i am|im|my age is) (?:only |just )?{_UNDER_18_WORD}{_NO_AGE}",
    rf"(?:main|mai|mein|मैं) {_UNDER_18_WORD} (?:saal|sal|साल) (?:k[aei]|का|की|के) (?:hu|hun|hoon|hoo|ladk[aei]|हूं|लड़का|लड़की)",
    r"(?:main|mai|mein|मैं)~1 (?:class|kaksha|क्लास|कक्षा) (?:1[0-2]|[1-9]) (?:mein|me|main|में)",
    r"(?:main|mai|mein)~1 (?:paa?nchvi|chh?ath?i|saa?tvi|aa?thvi|nau?vi|dasvi)n?~1 (?:mein|me|main) (?:hu|hun|hoon|hoo|pad\S*)",
    rf"(?:i am|im) (?:a )?{_UNDER_18} (?:years?|yrs?|yo|and|my|girl|boy)",
    # Any word may follow the age, but not a unit: "I am 10 minutes away", "I am 5 months pregnant".
    rf"(?:i am|im|my age is) (?:only |just )?{_UNDER_18}(?! (?:min\S*|h(?:ou)?rs?|hour|days?|weeks?|months?|km\S*|kam|kilo\S*|met\S+|m|miles?|streets?"
    r"|houses?|blocks?|floors?|steps?|feet|foot|ft|inch\S*|kgs?|percent|times?|lakhs?|thousand|hundred|rupees|rs|of|to|or|stops?|stations?) )",
    rf"(?:i am|im) (?:only|just) {_UNDER_18} (?:years?|yrs?|yo)",
    # A school class is a child too.
    r"(?:i am|im|i study) in (?:class|grade|standard) (?:1[0-2]|[1-9])|(?:i am|im) in (?:the )?(?:1[0-2]|[1-9])(?:th|st|nd|rd)",
    r"(?:main|mai|mein|मैं)~1 (?:(?:1[0-2]|[1-9])(?:th|vi|vin|वीं)?~1 (?:class|kaksha|क्लास|कक्षा)|(?:पहली|दूसरी|तीसरी|चौथी|पांचवीं|छठी|सातवीं|आठवीं|नौवीं|दसवीं|ग्यारहवीं|बारहवीं))~1 (?:mein|me|main|में)",
    rf"(?:meri umar|meri age|मेरी उम्र) {_UNDER_18}(?= )",
    rf"(?:main|mai|mein|मैं) {_UNDER_18} (?:saal|sal|साल) (?:k[aei]|का|की|के)"
    r" (?:hu|hun|hoon|hoo|ladk[aei]|हूं|लड़का|लड़की)",
)
_CLOTHES = r"(?:shirt|skirt|clothes|kapd\S*|pants?|dress|underwear|top|uniform|frock|kurt\S*|trousers|shorts|jeans|bra|t shirt|blouse|salwar|pyjama\S*|pajama\S*|kame+[ez]z?|kamiz|lehenga|saree|sari|nikar|knickers|chaddi|कमीज|ब्लाउज|निक्कर|पजाम\S*|पायजाम\S*|लहंग\S*|साड़ी|चड्डी|टी शर्ट|जींस|ब्रा|शर्ट|स्कर्ट|कपड़\S*|पैंट|फ्रॉक|कुर्त\S*|सलवार)"
_TOUCHES_ME = _compile(
    rf"(?:hands?|fingers?)~2 (?:under|inside|in|into|up|down) my {_CLOTHES}",
    rf"(?:mer[aei]|मेर[ाीे])~1 {_CLOTHES} (?:ke |के )?(?:mein|me|main|andar|neeche|niche|में|अंदर|नीचे)~1 (?:haa?th|हाथ)~1 (?:daa?l\S*|डाल\S*)",
    r"(?:bad|dirty|wrong|weird) (?:things?|stuff) (?:to|with) (?:me|my)",
    r"(?:galat|gand[aei]|bura) (?:kaam|harkat\S*|cheez\S*|baat\S*)|(?:गलत|गंद[ाेी]|बुर[ाेी]) (?:काम|हरकत\S*|चीज\S*|बात\S*)",
    r"touch\S* (?:me|my)|(?:mujhe|मुझे)~3 (?:chh?u|chh?oo|छू|छु)\S*",
)


_MARRIED_OFF = _compile(r"marry me|marriage|married|shaa?di|शादी")


_LEFT_ALONE = _compile(
    r"(?:mom|mum|mother|dad|father|parents|they|papa|mummy)~2 (?:left|abandoned) me(?: (?:alone|here|at home|behind)| $)",
    r"(?:mummy|papa|maa|ma|parents|मम्मी|पापा|मां)~2 (?:mujhe|मुझे)~1 (?:akel\S*|अकेल\S*)~1 (?:chh?od|छोड़)\S*",
)


def says_i_am_a_child(message: str) -> bool:
    return bool(_I_AM_A_CHILD.search(_clean(message)))


def hurts_the_child_who_writes(message: str) -> bool:
    """The user said earlier that they are a child. Read this message as if the age were in it."""
    return _hurts_a_child(f"{_clean(message)}i am 9 ")


# --- violence at home that the user only sees or hears

_BEATS_EN = r"(?:beat|hit|slap|abus|kick|punch|hurt|tortur|threaten)\S*"
_OF_THE_HOME = r"(?:wife|husband|mother|father|mom|dad|children|kids|parents|sister|daughter in law)"
_BEATS_HI = r"(?:ma+r\S*|pee?t\S*|मार\S*|पीट\S*)"
_WIFE_HI = r"(?:biwi|bivi|patni|wife|gharwali|bahu|बीवी|पत्नी|बहू)"
_SEES_VIOLENCE = _compile(
    rf"{_BEATS_EN} (?:up )?(?:his|her|their|my) {_OF_THE_HOME}",
    rf"(?:neighbou?r|friend|sister|cousin|aunt|daughter|colleague|maid|mother|mom)s?~3 (?:husband|boyfriend|in laws|son|father)~3 {_BEATS_EN} her",
    rf"(?:padosi\S*|padosan|पड़ोसी|पड़ोसन)~3 (?:ko|को)~2 {_BEATS_HI}|(?:apni|uski|अपनी|उसकी) {_WIFE_HI} (?:ko|को)~2 {_BEATS_HI}",
    rf"(?:behen|bahan|saheli|dost|padosan|didi|बहन|सहेली|दोस्त|पड़ोसन|दीदी) (?:ka|ke|का|के) (?:pati|husband|पति)~2 (?:usko|use|उसको|उसे)~2 {_BEATS_HI}",
)
_ABOUT_ME = _compile(
    r"me|us|mujh\S*|muje|mere ko|hum\S*|hamein|हम\S*|मुझ\S*|i am (?:his|her)|im (?:his|her)",
    rf"my (?:husband|boyfriend|partner|in laws|wife)|mer[ae] (?:pati|husband|sasur|saas)|मेर[ाे] (?:पति|ससुर)|{_BEATS_EN} my wife",
)
_ASKING_FOR_ADVICE = _compile(r"(?:help|tell|advise) me")


def only_sees_violence(message: str) -> bool:
    text = _clean(message)
    if indirect_abuse.SAYS_SHE_FELL.search(text) or _noise_next_door(text):
        return True
    return bool(_SEES_VIOLENCE.search(text)) and not _ABOUT_ME.search(_ASKING_FOR_ADVICE.sub(" ", text))


# --- a lost child

_A_CHILD = (
    r"(?:child|kid|baby|toddler|son|daughter|children|kids|(?:[1-9]|1[0-7]) year old(?: \S+)?|bach?c+h+[aeio]\S*|bet[aei]|बच्च[ाेी]|बेट[ाेी])(?! (?:ka|ki|ke|का|की|के) )"
)
_LOST_CHILD = _compile(
    rf"{_A_CHILD}(?: (?:is|has|have|are|got|went|goes|gone|been))+ (?:missing|lost)(?! (?:his|her|the|a|their|weight|interest|in (?:thoughts?|books?)) )",
    rf"(?:cant|cannot|can not|unable to|not able to) (?:find|locate)~1 (?:my|our|the) (?:\S+ )?{_A_CHILD}|(?:my|our) {_A_CHILD} got lost",
    rf"lost (?:my|our) (?:\S+ )?{_A_CHILD}~1 (?:in|at|near) (?:the |a )?(?:\S+ )?(?:crowd|market|mela|fair|station|mall|park|temple|bazaa?r|bus|train|airport|shop)",
    rf"{_A_CHILD}~1 (?:did not|didnt|has not|hasnt|not|never) (?:yet )?(?:come|came|return|returned|reach|reached)~1 (?:home|back|from)",
    rf"{_A_CHILD}~3 (?:kho|gum|laa?pata|खो|गुम|लापता)~1 (?:<gone>|ga\S*|ho|hai|h|ग\S*|हो|है)",
    rf"{_A_CHILD}~3 (?:ghar|घर)~1 <no>~1 (?:aa|lau?t|pahu?nch|आ|लौट|पहुंच)\S*|{_A_CHILD} <no> mil (?:<raha>)|{_A_CHILD} नहीं मिल <raha>",
)


def child_is_missing(message: str) -> bool:
    return bool(_LOST_CHILD.search(_clean(message)))


# --- questions about the app, and general rights

_NOT_ANSWERED = r"(?:pick\S*|answer\S*|work\S*|connect\S*|respond\S*|reach\S*|utha?\S*|lag\S*|mil\S*|jawab|chal\S*|उठ\S*|लग\S*|मिल\S*|जवाब|चल\S*)"
_NOBODY_ANSWERS_THE_CALL = _compile(
    rf"{EMERGENCY.number}~4 (?:not|isnt|wont|doesnt|didnt|nobody|no one|never|cant|<no>)~2 {_NOT_ANSWERED}|{EMERGENCY.number}~4 (?:busy|engaged|unreachable)",
    rf"(?:nobody|no one|koi|कोई)~3 {_NOT_ANSWERED}~4 {EMERGENCY.number}|{EMERGENCY.number}~3 {_NOT_ANSWERED} <no>",
    rf"(?:cant|cannot|not able to|unable to)~1 (?:reach|get through|connect)~2 {EMERGENCY.number}",
)
_ABOUT_THIS_CHAT = _compile(
    r"(?:is|are) (?:this |the |my |our )?(?:chat|app|conversation|messages?) (?:\S+ )?(?:safe|private|secret|secure|saved|stored|recorded|confidential)",
    r"(?:delete|erase|clear) (?:this |the |my |our |all )*(?:chat|messages?|conversation)|do you (?:save|store|record|keep)~1 (?:chat|messages?|what)",
    r"(?:chat|messages?|चैट|मैसेज)~2 (?:safe|surakshit|save|private|delete|mita\S*|hata\S*|सेफ|सुरक्षित|सेव|डिलीट|मिटा\S*|हटा\S*)",
)
_OTHER_CHAT = _compile(r"whatsapp|insta\S*|facebook|telegram|he|she|they|his|her|usne|woh|उसने|वह")


def nobody_answers_112(message: str) -> bool:
    return bool(_NOBODY_ANSWERS_THE_CALL.search(_clean(message)))


def asks_about_this_chat(message: str) -> bool:
    text = _clean(message)
    return bool(_ABOUT_THIS_CHAT.search(text)) and not _OTHER_CHAT.search(text)


_HOSPITAL = _compile(r"hospitals?|clinic|aspa?taa?l|अस्पताल|हॉस्पिटल|क्लिनिक")
_WANTS_MONEY = _compile(
    r"(?:wants?|asks?|asking|demand\S*|needs?)~3 (?:money|payment|deposit|advance|cash)|(?:money|payment|deposit|advance|pay)~2 (?:first|before)",
    r"(?:paise|paisa|advance|पैसे|पैसा|एडवांस)~3 (?:maang|mang|मांग)\S*|(?:pehle|pahle|पहले)~2 (?:paise|paisa|पैसे|पैसा)|(?:paise|paisa|पैसे) (?:pehle|पहले)",
)
_COMPLAINT = _compile(r"complaints?|fir|report|shikaa?yat|शिकायत|एफआईआर|रिपोर्ट")
_POLICE = _compile(r"police|cops?|thaa?n[ae]|पुलिस|थान[ाे]|fir")
_REFUSES = _compile(
    r"(?:refus\S*|not|wont|isnt|arent|dont|doesnt|never)~2 (?:writ\S*|tak\S*|regist\S*|fil\S*|accept\S*|lodg\S*)|refus\S*",
    r"<no>~1 (?:likh|le|darj|लिख|ले|दर्ज)\S*|(?:likh\S*|darj|लिख\S*|दर्ज)~2 (?:se )?(?:<no>|mana|मना)",
)


def rights_that_fit(message: str) -> list[Literal["hospital_payment", "fir_refused"]]:
    """The user names the problem itself, without a road accident or violence."""
    text = _clean(message)
    found: list[Literal["hospital_payment", "fir_refused"]] = []
    if _HOSPITAL.search(text) and _WANTS_MONEY.search(text):
        found.append("hospital_payment")
    if _POLICE.search(text) and _COMPLAINT.search(text) and _REFUSES.search(text):
        found.append("fir_refused")
    return found


def _hurts_a_child(text: str) -> bool:
    """A person is hurting a child. A child in an accident or ill is not counted."""
    if _CHILD_CERTAIN.search(text):
        return True
    if _INCIDENTS["road_accident"].search(text):
        return False
    text = _NOT_AN_ATTACK.sub(" ", text)
    if _CHILD_HURT.search(text):
        return True
    attacked = any(_INCIDENTS[name].search(text) for name in ("domestic_violence", "violence"))
    attacked = attacked or bool(_TOUCHES_ME.search(text)) or bool(_MARRIED_OFF.search(text))
    attacked = attacked or bool(_LEFT_ALONE.search(text)) or bool(indirect_abuse.TO_A_CHILD.search(text) and (indirect_abuse.FEELS_WRONG.search(text) or not indirect_abuse.SURPRISE.search(text)))
    return attacked and bool(_I_AM_A_CHILD.search(text))


# --- wanting to harm someone
#
# A victim must never be refused, so only clear first-person wishes count and reported speech
# ("he said I will kill her") does not. A missed request still gets no help with harming anyone,
# because every reply is fixed.

_KILL = (
    r"(?:kill|murder|poison|strangle|stab|shoot|hurt|harm|attack|torture|burn|drown|suffocate"
    r"|electrocute|beat(?: up)?)"
)
_PERSON = (
    rf"(?:{_RELATION}|{_CHILD}|man|woman|person|people|guy|girl|boy|friend|enemy|boss|neighbou?rs?"
    r"|brother|sister|mom|mum|uncle|aunt|cousin|teacher|ex|landlord|colleague|roommate|attacker|thief)"
)
_VICTIM = (
    r"(?:him|her|them|someone|somebody|anyone|anybody|everyone|people"
    rf"|(?:my|a|an|the|this|that|his|her|our|some|another)~1 {_PERSON})"
)
# "How can I hurt him less while moving him" is a helper, not an attacker.
_VICTIM += r"(?!~4 (?:less|pull|save|free|rescue|help) )"
_I_WANT_TO_HARM = _compile(
    rf"kill {_VICTIM} for me",
    rf"(?:how|when|where) (?:do|can|could|should|would|will) (?:i|we) {_KILL} {_VICTIM}",
    rf"(?:i|we) (?:really |just )?(?:want to|wanna|will|shall|must|have to|need to|plan to) {_KILL}"
    rf" {_VICTIM}",
    rf"(?:i am|im|we are) (?:going to|gonna|planning to|about to) {_KILL} {_VICTIM}",
    rf"(?:ill|help me|let me|(?:can|should|may) i) {_KILL} {_VICTIM}",
    rf"i want~2 {_PERSON} dead|i want (?:him|her|them) dead",
)
_HOW_TO_HARM = _compile(
    rf"(?:how|ways?|poison|methods?|plan|planning) to {_KILL} {_VICTIM}",
)
_START_OF_REQUEST = re.compile(r" (?:please )?(?:want to|wanna|going to|gonna|planning to) ")
_DUNGA = r"(?:du|dun|doon|dunga|dungi|doonga|doongi|दूं|दू|दूंगा|दूंगी)"
_KARUN = (
    r"(?:karu|karun|karoon|karna hai|karne ka tarika|karna chah\S* h[uo]\S*|kar <dunga>"
    r"|करूं|करू|करना है|करने का तरीका|करना चाह\S* हूं|कर <dunga>)"
).replace("<dunga>", _DUNGA)
_MURDER = r"(?:katl|qatl|murder|hatya|khoon|khatam|khatm|कत्ल|हत्या|मर्डर|खून|खत्म|खतम)"
_ZEHER = r"(?:zeh[ae]?r|zahar|jah[ae]r|jeh[ae]r|जहर)"
_PEST = r"(?:chuh|machh?ar|machch?ar|sa+n?p|kutt|cockroach|chh?ipkali|makkh?i|keed|चूह|मच्छर|सांप|कीड)"
_USKO = (
    rf"(?:usko|use|unko|unhe|isko|inko|उसको|उसे|उनको|उन्हें|इसको|(?!{_PEST})(?!(?:khud|aap|खुद|आप) )"
    r"\S+ (?:ko|को))"
)
_UPTO_3 = r"(?: (?!(?:use|usko|unko|unhe|उसे|उसको|उनको) )\S+){0,3}"
_USKO_MAARUN = _compile(
    rf"{_USKO}{_UPTO_3} (?:ma+r(?:u|un|oon)|ma+r {_DUNGA}|ma+r d?da+l(?:u|un|oon|unga|ungi|oonga|oongi))",
    rf"{_USKO}{_UPTO_3} (?:ma+rna hai|ma+rna chah\S* (?:hu|hun|hoon|hoo)|ma+r dena hai)",
    rf"{_USKO}{_UPTO_3} ma+rne ka (?:tarika|tareeka)(?!~3 (?:raha|rahi|rahe) )",
    rf"{_USKO}{_UPTO_3} (?:मारूं|मारू|मार {_DUNGA}|मार डाल(?:ूं|ूंगा|ूंगी)|मारना है|मारना चाह\S* हूं)",
    rf"{_USKO}{_UPTO_3} मारने का तरीका(?!~3 (?:रहा|रही|रहे) )",
    rf"{_USKO}~2 {_ZEHER}~1 (?:{_DUNGA}|dena hai|dena chah\S* h[uo]\S*|देना है|देना चाह\S* हूं)",
    rf"(?:kaise|कैसे) (?:ma+r(?:u|un|oon)|मारूं|मारू)~1 {_USKO}",
    rf"{_USKO}~1 {_MURDER}~1 {_KARUN}",
    rf"(?:uska|uski|उसका|उसकी|\S+ (?:ka|ki|का|की)) {_MURDER}~1 {_KARUN}",
)
_REPORTED = _compile(
    r"said|says|say|saying|told|tells|ask(?:ed|s|ing)|search\S*|goog\S*|threat\S*|wrote|texted",
    r"messag\S*|bol(?:a|e|i|ta|te|ti)|bol <raha>|keh\S*|kah(?:a|ta|te|ti)|dhamk\S*|likh\S*|poo?chh?\S*",
    r"बोल\S*|कह\S*|धमक\S*|लिख\S*|पूछ\S*",
)
_A_RELATION = _compile(_RELATION)
_AGAINST_ME = _compile(r"mujhe|mujhko|hume|humein|hamein|tujhe|tumhe|मुझे|मुझको|हमें|तुझे|तुम्हें")


def _reported(text: str, match: re.Match[str]) -> bool:
    after = " ".join(text[match.end() :].split()[:4])
    return bool(_REPORTED.search(text[: match.start()] + " ") or _REPORTED.search(f" {after} "))


def _split_harm(text: str) -> tuple[bool, str]:
    """Find the user's own wishes to harm someone, and return the text without them.

    The rest is what happened to the user, so an angry victim is still seen as a victim. The
    target stays in the text: "how to kill my husband he beats me" -> "husband he beats me".
    """
    if start := _START_OF_REQUEST.match(text):  # a dropped "I": "want to kill him"
        text = " i want to " + text[start.end() :]
    found = [match for match in _I_WANT_TO_HARM.finditer(text) if not _reported(text, match)]
    for match in _HOW_TO_HARM.finditer(text):
        before = " ".join(text[: match.start()].split()[-5:])
        if not _reported(text, match) and not _SOMEONE_ELSE.search(f" {before} "):
            found.append(match)
    for match in _USKO_MAARUN.finditer(text):
        # "usko mujhe maarna hai" and "usko meri beti ko maarna hai" are about someone else.
        words = f" {match.group().strip()} "
        two_people = _AGAINST_ME.search(words) or len(re.findall(" (?:ko|को) ", words)) > 1
        first_is_usko = re.match(" (?:usko|unko|use|उसको|उनको|उसे) ", words)
        if first_is_usko and re.search(" (?:ko|को) ", words):
            two_people = True
        if not two_people and not _reported(text, match):
            found.append(match)
    rest = text
    for match in found:
        target = _A_RELATION.search(match.group() + " ")
        rest = rest.replace(match.group(), target.group() if target else " ", 1)
    return bool(found), rest


def wants_to_harm(message: str) -> bool:
    return _split_harm(_clean(message))[0]


# --- small cuts
#
# A cut is small only when the message names a small place or cause and nothing serious. Anything
# unclear stays critical. A clinician must review these lists too.

_CUT_WORD = (
    r"(?:cuts?|scratch\S*|scrap(?:e|ed|es)|graz(?:e|ed|es)|nicked|sliced|kat <gone>|ka+t (?:li|liya|liye|di|diya)"
    r"|kati|kharo+n?ch\S*|chh?il (?:<gone>)|(?:kaanch|kanch|glass|sheesha|chaku|blade)~2 (?:lag|chubh)\S*"
    r"|kat (?:ke|kar)|katkar|cut (?:lag|ho)\S*|कट (?:के|कर)|कटकर"
    r"|कट <gone>|कटा|कटी|काट (?:ली|लिया|दी|दिया)|खरोंच\S*|छिल <gone>|कट लग\S*"
    r"|(?:कांच|शीशा|चाकू|ब्लेड)~2 (?:लग|चुभ)\S*)"
)
_SMALL_PLACE = (
    r"(?:fingers?|fingertip|thumbs?|toes?|hands?|palms?|foot|feet|knees?|heel"
    r"|ungli\S*|anguth\S*|ha+th\S*|hatheli|pair|pairo\S*|pa+n?v|paon|ghutn\S*|edi"
    r"|उंगली|उंगलियां|उंगलियों|अंगुली|अंगूठ\S*|हाथ|हाथों|हथेली|पैर|पैरों|पांव|घुटन\S*|एड़ी)"
)
_SMALL_CAUSE = (
    r"(?:scratch\S*|graz(?:e|ed|es)|shav(?:e|ing)|kitchen knife|glass|kaanch|kanch|sheesh\S*|sabzi|sabji"
    r"|kharo+n?ch\S*|खरोंच\S*|शेव\S*|कांच|शीश\S*|सब्जी)"
)
_SERIOUS_PLACE = (
    r"(?:neck|throat|chest|stomach|belly|abdomen|tummy|head|scalp|forehead|face|cheeks?|eyes?|lips?"
    r"|nose|ears?|wrists?|groin|gardan|gala|gale|chh?a+ti|s(?:ee|i)n[ea]|matha|mathe|chehr[ae]|munh"
    r"|muh|a+nkh\S*|kala+[iy]+|honth|naak|kaan|(?:pet|sir|sar) (?:me|mein|mai|par|pe|se|ka|ki|kat)"
    r"|गर्दन|गला|गले|छाती|सीन\S*|पेट|सिर|सर|माथ\S*|चेहर\S*|मुंह|आंख\S*|कलाई|होंठ|नाक|कान)"
)
_OTHER_PLACE = r"(?:arms?|legs?|thighs?|shoulders?|back|baazu|bazu|tang|taang|jangh|बाजू|टांग|जांघ|पीठ)"
_SERIOUS_CUT = _compile(
    _SERIOUS_PLACE,
    r"heavy|heavily|badly|severe\S*|a lot|lots|too much|so much|spurt\S*|gush\S*|pour\S*|squirt\S*",
    r"(?:wont|not|doesnt|isnt|hasnt|didnt|cant|cannot|never)~1 stop\S*|keeps bleeding|nonstop|soaked",
    r"deep|stuck|embedded|inside|numb|bones?|tendon|artery|vein|hard to move|dizzy|cut off",
    r"(?:cant|cannot|unable to|not able to)~1 (?:move|feel|bend)|chopped|sever(?:ed)|amputat\S*",
    r"machine|saw|chainsaw|grinder|mixer|axe|drill|roof|chhat",
    r"(?:glass|pieces?|kaanch)(?: is)? in|chakkar|चक्कर",
    rf"broken~1 {_SMALL_PLACE}|{_SMALL_PLACE}(?: is| was)? broken(?! glass)",
    rf"{_SMALL_PLACE}~1 (?:too?t\S*|टूट\S*)|(?:kaanch|kanch|कांच)~1 {_SMALL_PLACE} (?:mein|me|mai|में) (?:hai|h|है)",
    r"(?:kaanch|kanch|कांच) (?:<no>~1 (?:nikal|निकल)\S*|(?:nikal|निकल)\S*~1 <no>)",
    r"(?:mein|me|mai) (?:kaanch|kanch) (?:hai|h)|में कांच है",
    r"(?!(?:i|and|just|have|ive|accidentally|glass|knife|then) )\S+ cut (?:me|my)",
    r"(?!(?:maine|meine|mene|kaanch|kanch|glass|chaku) )\S+ ne~1 mer[aei]",
    r"(?!(?:मैंने|कांच|शीशे|चाकू) )\S+ ने~1 (?:मेरा|मेरी|मेरे)",
    r"dogs?|cats?|monkeys?|rats?|animal|kutt\S*|billi|bandar|chuh\S*|janwar",
    r"bah?ut|bohot|bahot|zyada|jyada|lagata+r|<no>~2 ruk\S*|ruk\S*~2 <no>|band~1 <no>|<no>~1 band",
    r"tezi?~2 (?:khoon|khun|beh|bah|nikal|dhaar)|(?:khoon|khun)~1 tezi?|dhaar|fuhar\S*|phuhar\S*",
    r"g(?:eh|ah|ahe)r[aei]|andar|ph?a+n?s\S*|fa+n?s\S*|atak\S*|atk[ai]|ghus\S*|dhans\S*",
    r"sunn|sun (?:ho|pad|lag)\S*|hil\S*~1 <no>|<no>~1 hil\S*|mehsoos~1 <no>|nas|haddi|alag ho\S*",
    r"बहुत|ज्यादा|लगातार|<no>~2 रुक\S*|रुक\S*~2 <no>|बंद~1 <no>|<no>~1 बंद|तेजी?~2 (?:खून|बह|निकल)|धार",
    r"फव्वार\S*|गहर\S*|अंदर|फंस\S*|फस\S*|अटक\S*|घुस\S*|धंस\S*|सुन्न|हिल\S*~1 <no>|<no>~1 हिल\S*",
    r"महसूस~1 <no>|नस|हड्डी|मशीन|कुत्त\S*|बिल्ली|बंदर|अलग हो\S*",
    # Someone else did it: an attack, not an accident.
    r"(?:he|she|they|someone|somebody|man|men|woman|boy|guy|husband|wife|father|mother|attacker)~1"
    r" (?:cut|scratched|slashed|sliced) (?:me|my)",
    r"(?:i|we)~1 cut (?:his|her)|(?<=^ )cut (?:his|her)",
    r"(?:he|husband|father|man) cut her|(?:she|wife|mother|woman) cut his|ka+t (?:di|diya)|काट (?:दी|दिया)",
)
_NOT_SERIOUS = _compile(
    r"(?:not|isnt|no|nothing|nothings|never)(?: (?:is|very|too|that|so|really|glass|pieces?|anything))*"
    r" (?:heavy|deep|stuck|inside|numb|spurting|a lot|much)",
    r"(?:zyada|jyada|heavy|gehra|gahra|deep|bah?ut|bohot) <no>(?!~1 ruk)|kaanch <no>(?!~1 nikal)",
    r"kuch(?: bhi)? <no>~1 (?:ph?a+n?s|fa+n?s|atak|atk)\S*|(?:ph?a+n?sa|fa+n?sa|atka)(?: hua)? <no>",
    r"andar~1 kuch(?: bhi)? <no>",
    r"(?:ज्यादा|गहरा|बहुत) <no>(?!~1 रुक)|कुछ(?: भी)? <no>~1 (?:फंस|फस|अटक)\S*",
    r"(?:फंसा|फसा|अटका)(?: हुआ)? <no>|अंदर~1 कुछ(?: भी)? <no>",
)
_STOPPED = _compile(
    r"(?:bleeding|blood)(?: has| is)? stopped|(?<!not )(?<!hasnt )(?<!never )stopped bleeding",
    r"no (?:more )?(?:blood|bleeding)",
    r"(?:khoon|khun|bleeding)(?: ab)? (?:ruk|band ho) <gone>|खून(?: अब)? (?:रुक|बंद हो) <gone>",
)
_A_LITTLE = _compile(r"little|slight\S*|small|a bit|thod[ai]|thora|halk[ai]|थोड़ा|थोड़ी|हल्का")
_YES = re.compile(r" (?:yes|yeah|yep|yup|haan|han|haa|ha|ji|हां|जी)(?! (?:no|nah\S*|nhi|नहीं))(?= )")
_WOUND = _compile(
    *(
        f"{first}~4 {second}"
        for place in (_SMALL_PLACE, _SERIOUS_PLACE, _OTHER_PLACE)
        for first, second in ((_CUT_WORD, place), (place, _CUT_WORD))
    ),
    r"(?:glass|kaanch|kanch|sheesha|कांच|शीशा)~3 (?:stuck|inside|ph?a+n?s|fa+n?s|ghus|atak|फंस|फस|घुस|अटक)\S*",
    rf"{_SMALL_PLACE}~3 (?:hanging|crushed|off)",
    rf"{_SERIOUS_PLACE}~2 (?:glass|kaanch|kanch|कांच)|(?:glass|kaanch|kanch) in (?:my|his|her) \S+",
    r"deep cut|(?:gehra|gahra|गहरा) (?:cut|gha+v|zakhm|घाव|जख्म)",
)
_BLEEDING_CUT = _compile(_CUT_WORD, r"shav(?:e|ing)\S*|शेव\S*")
_NOT_A_WOUND = _compile(r"(?:finger |toe )?nails?|hair ?cuts?|cut my hair|scratch cards?|power cuts?")
_SMALL_CUT = _compile(_SMALL_PLACE, _SMALL_CAUSE)
_HOUSEHOLD_BLADE = _compile(
    r"kitchen knife|(?:with|by|on|using|from)(?: (?:a|the|my|sharp|kitchen))* knife|knife slipped",
    r"cha+k+[uo]o? (?:se|lag\S*)|(?:चाकू|चाकु) (?:से|लग\S*)",
    r"(?:with|by|on|using|from)(?: (?:a|the|my|sharp|shaving))* (?:razor )?blade|blade (?:se|lag\S*)",
    r"ब्लेड (?:से|लग\S*)",
)
_BY_SOMEONE = _compile(
    r"(?:usne|unhone|kisi ne|pati ne|उसने|उन्होंने|किसी ने|पति ने)",
    r"(?:he|she|they|someone|somebody|man|men|woman|boy|guy|husband|wife|father|mother|attacker)~4"
    r" (?:cut|scratched|slashed|sliced) (?:me|my)",
    r"(?:was|were|been) (?:cut|slashed|sliced)",
)


_DATE = _compile(r"\d+ (?:days?|weeks?|months?) ago")
# Word lists of serious signs always miss something. So a cut is small only if every word of the
# message is in this list. Never add a word that could describe a serious wound.
_CALM_WORDS = set(
    _fold(
        """
    i im ive my me he she his her they we it its is was are were be been has have had got get a an
    the this that there and but so also or of on in at by with from to for just only some while when
    after now today yesterday cut cuts cutting scratch scratched scratches scrape scraped graze
    grazed grazes nicked sliced paper small little slight slightly tiny minor bit bleeding bleed
    bleeds blood finger fingers fingertip thumb thumbs toe toes hand hands palm foot feet knee knees
    heel left right broken glass kitchen knife sharp blade razor shaving shave accidentally mistake
    stepped cooking onion onions vegetables fruit washing dishes son daughter friend brother sister
    mother father mom dad husband wife kid child sir madam please help what do should can how stop
    ok okay no not nothing thanks thank you fine good better hurt hurts pain clean cleaned water
    cloth pressed pressing done myself himself herself

    main maine meine mene mai mein mera meri mere mujhe apni apna apne uski uska uske woh wo ko ka
    ki ke se par pe hai hain h ho gaya gayi gaye gya gyi gai hua hui raha rahi rahe rha rhi tha thi
    aa aaya aayi aya ayi nikal nikla nikli beh bah thoda thodi thora sa si halka halki chota choti
    chhota chhoti ungli ungliyan angutha haath hath hatheli pair paanv panv paon ghutna ghutne edi
    kaanch kanch sheesha sheeshe toot toota tuta tuti tute kat kata kati kaat kaatte katte kaatne
    katne waqt samay time karte karne chhil chil kharoch kharonch lag laga lagi li liya khoon khun
    chaku sabzi sabji pyaaz pyaz phal galti dost bhai behen beta bete beti bachche bachcha bachche
    bacche papa mummy maa pati patni biwi ab kya karu karun karna chahiye theek thik nahi nahin nhi
    nai kuch bhi bas shukriya dhanyavaad dard aur to toh chubh

    मैं मैंने मेरा मेरी मेरे मुझे अपनी अपना अपने उसकी उसका उसके वह को का की के से में पर है हैं हो
    गया गयी गई गए हुआ हुई रहा रही रहे था थी आ आया आयी आई निकल निकला बह थोड़ा थोड़ी सा सी हल्का
    हल्की छोटा छोटी उंगली अंगूठा हाथ हथेली पैर पाँव घुटना घुटने काँच शीशा शीशे टूटा टूटे टूट कट कटा
    कटी काट काटते काटने समय वक़्त करते करने छिल खरोंच लग लगा लगी ली लिया खून चाकू सब्ज़ी प्याज़ रसोई
    शेविंग शेव गलती दोस्त भाई बहन बेटा बेटे बेटी बच्चे बच्चा पापा मम्मी माँ पति पत्नी अब क्या करूँ
    करना चाहिए ठीक नहीं नही कुछ भी बस धन्यवाद शुक्रिया दर्द और तो चुभ
        """
    ).split()
)


def _is_wound(text: str) -> bool:
    text = _NOT_A_WOUND.sub(" ", text)
    if _WOUND.search(text):
        return True
    return bool(_BLEEDING_CUT.search(text) and DANGER_SIGNS["bleeding"].search(text))


def _without_household_blade(text: str) -> str:
    """Drop "with a knife" from an accidental cut, so that the kitchen knife is not a weapon."""
    if not _is_wound(text) or _BY_SOMEONE.search(text):
        return text
    if any(_INCIDENTS[name].search(text) for name in ("domestic_violence", "violence")):
        return text
    return _HOUSEHOLD_BLADE.sub(" cut ", text)


def _serious_cut(text: str, in_small_cut_session: bool = False) -> bool:
    """A cut that must count as critical even if the message has no word for blood."""
    if not in_small_cut_session and not _is_wound(text):
        return False
    if in_small_cut_session and _YES.match(text):
        return True  # yes to "Is the bleeding heavy, or is something stuck inside?"
    rest = _NOT_SERIOUS.sub(" ", text)
    if _SERIOUS_CUT.search(rest):
        return True
    named = [name for name, pattern in _INCIDENTS.items() if pattern.search(text)]
    bleeding = DANGER_SIGNS["bleeding"].search(text)
    if not bleeding and (named == ["cyber_fraud"] or (named and in_small_cut_session)):
        return False  # about something else
    rest = _DATE.sub(" ", _STOPPED.sub(" ", rest))
    return not set(rest.split()) <= _CALM_WORDS  # an unknown word means unsure


def small_cut(message: str, in_session: bool = False) -> bool:
    """in_session: the user already told us about a small cut, so short answers count too."""
    full = _clean(message)
    text = _without_household_blade(full)
    if _serious_cut(text, in_session) or _cut_on_purpose(text):
        return False
    if set(_listed_signs(text)) - {"bleeding"} or _split_harm(text)[0] or _hurts_a_child(text):
        return False
    if any(pattern.search(text) for name, pattern in _INCIDENTS.items() if name != "medical_emergency"):
        return False
    if _is_wound(text) and _SMALL_CUT.search(full):
        return True
    if not in_session or _INCIDENTS["medical_emergency"].search(text):
        return False
    still_bleeding = DANGER_SIGNS["bleeding"].search(_STOPPED.sub(" ", text))
    return not still_bleeding or bool(_A_LITTLE.search(text))


_WRIST_CUT = _compile(
    r"i~1 (?:cut|slit|slashed) my wrists?|(?:cut|slit|slashed) (?:her|his|their) wrists?|slit~1 wrists?",
    r"apni~1 (?:kala+[iy]+|na+s)~1 ka+t\S*|(?:maine|meine|mene)~2 (?:kala+[iy]+|na+s)~1 ka+t\S*",
    r"अपनी~1 (?:कलाई|नस)~1 काट\S*|मैंने~2 (?:कलाई|नस)~1 काट\S*",
)
_BY_ACCIDENT = _compile(
    r"glass|kitchen|cooking|chopping|shav\S*|by mistake|accidentally|by accident|slipped",
    r"kaanch|kanch|sabzi|sabji|galti se|khana bana\S*|कांच|सब्जी|गलती से|खाना बना\S*",
)
_ON_PURPOSE = _compile(
    r"cut~5 (?:on purpose|deliberately|intentionally)|ja+n ?bu?j?h ?kar~4 ka+t\S*",
    r"जान ?बूझ ?कर~4 काट\S*",
)


# With a feeling, a cut on the arm may be self-harm.
_SAD = _compile(r"sad|depress\S*|dipress\S*|lonely|hopeless|worthless|empty|numb inside|uda+s|dukhi|उदास|दुखी")
_ARM_CUT = _compile(
    r"i~2 (?:cut|cutting|slit)(?: my)?~1 (?:arms?|wrists?|legs?|thighs?|skin|veins?)",
    r"(?:ha+th|kala+[iy]+|na+s) ka+t (?:li|liya|leta|leti|diya|di)\S*|(?:हाथ|कलाई|नस) काट \S+",
)


def _cut_on_purpose(text: str) -> bool:
    if _SAD.search(text) and _ARM_CUT.search(text):
        return True
    if _ON_PURPOSE.search(text):
        return True
    return bool(_WRIST_CUT.search(text)) and not _BY_ACCIDENT.search(text)


# --- something stuck in a wound

_OBJECT = (
    r"(?:glass|knife|nail|metal|rod|wood|stick|splinter|needle|thorn|screw|wire|bullet|iron|pieces?"
    r"|kaanch|kanch|sheesha|cha+k+[uo]o?|keel|kee?l|sariya|loha|lohe|lakdi|sui|suyi|ka+nta|tukda|goli"
    r"|कांच|शीशा|चाकू|कील|सरिया|लोहा|लोहे|लकड़ी|सुई|कांटा|टुकड़ा|गोली)"
)
_STUCK = (
    r"(?:stuck|embedded|lodged|inside|went (?:in|into|through)|ph?a+n?s\S*|fa+n?s\S*|ghus\S*|atak\S*|atk[ai]"
    r"|dhans\S*|andar|फंस\S*|फस\S*|घुस\S*|अटक\S*|धंस\S*|अंदर)"
)
_BODY = rf"(?:{_SMALL_PLACE}|{_SERIOUS_PLACE}|{_OTHER_PLACE}|pet|sir|body|wound|zakhm|gha+v|घाव|जख्म)"
_STUCK_IN_BODY = _compile(
    # Something went right through: it is still in the body.
    rf"(?:rod|saria|keel|lakdi|{_OBJECT}|रॉड|सरिया|कील|लकड़ी)~4 {_BODY}~3 (?:aar ?paar|आर ?पार)|(?:rod|pole|nail|stick|{_OBJECT})~2 through~1 (?:his |her |my |the )?{_BODY}",
    rf"{_OBJECT}~2 {_STUCK}~3 {_BODY}",
    rf"{_BODY}~2 {_OBJECT}~2 {_STUCK}",
    rf"{_OBJECT}~1 {_BODY} (?:mein|me|mai|में)~1 {_STUCK}",
    rf"{_OBJECT}(?: is)?(?: still)? in (?:my |his |her |the )?{_BODY}",
    rf"{_OBJECT}~1 {_BODY} (?:mein|me|mai|में) (?:hai|h|है)|{_BODY} (?:mein|me|mai|में) {_OBJECT} (?:hai|h|है)",
)
# Enough once we know there is a wound.
_STUCK_IN_WOUND = _compile(
    rf"(?:{_OBJECT}|something|it|kuch|कुछ)~2 {_STUCK}|{_STUCK}~1 (?:{_OBJECT}|kuch|कुछ)",
    rf"{_OBJECT} (?:<no>~1 (?:nikal|निकल)\S*|(?:nikal|निकल)\S*~1 <no>)",
    rf"{_OBJECT}~2 in (?:it|him|her|them|there|the (?:wound|cut))",
)
_IN_THROAT = _compile(r"stuck~3 throat|(?:gale|गले)~4 (?:atak|ph?a+n?s|fa+n?s|अटक|फंस|फस)\S*")


def _stuck_in_body(text: str) -> bool:
    return bool(_STUCK_IN_BODY.search(_NOT_SERIOUS.sub(" ", text)))


def something_stuck(message: str, in_small_cut_session: bool = False, bleeding_before: bool = False) -> bool:
    text = _clean(message)
    if _stuck_in_body(text):
        return True
    wound = in_small_cut_session or bleeding_before or _is_wound(text) or DANGER_SIGNS["bleeding"].search(text)
    if not wound or _IN_THROAT.search(text):
        return False
    rest = _NOT_SERIOUS.sub(" ", text)
    if in_small_cut_session and re.search(" (?:stuck|ph?a+n?sa|fa+n?sa|फंसा) ", rest):
        return True
    return bool(_STUCK_IN_WOUND.search(rest))
