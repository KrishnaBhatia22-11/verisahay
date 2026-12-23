"""Word rules that read a message. No AI. Must not import FastAPI.

STARTER LIST: a clinician must review the danger signs before any real use.
The rules lean towards false alarms: a denied danger ("no blood") still counts as danger.

How matching works: the message is cleaned to words with one space between them, and every
pattern must start and end at a space. This gives whole-word matching in every script. Regex \\b
is not used, because it breaks Hindi words at vowel signs.

Pattern shorthand: ~3 means "up to 3 other words", and <no> means "not" in Hindi or Hinglish.
"""

import re
import unicodedata

from app.schemas import IncidentType, Language

_NO = r"(?:nah(?:i+|in|ee|een)|nhi|nhin|nai|नहीं|नही|नहि)"
_RAHA = r"(?:rah[aei]|rh[aei]|रहा|रही|रहे)"
_GONE = r"(?:gay[aei]|gy[aei]|gai|gye|गया|गयी|गई|गए|गये)"


def _fold(text: str) -> str:
    """Treat spelling twins as equal: ख़ून/खून, साँस/सांस, बन्दूक/बंदूक."""
    text = unicodedata.normalize("NFKD", text).replace("\u093c", "")
    return text.replace("\u0901", "\u0902").replace("न्द", "ंद")


def _clean(text: str) -> str:
    text = _fold(text.lower())
    text = re.sub("['’‘`\u200b-\u200d]", "", text)
    text = re.sub(r"[^a-z0-9\u0900-\u0963\u0966-\u097f]+", " ", text)
    text = re.sub(r"([a-z])\1{2,}", r"\1\1", text)  # khoooon -> khoon
    return f" {text.strip()} "


def _compile(*patterns: str) -> re.Pattern[str]:
    joined = "|".join(patterns)
    joined = joined.replace("<no>", _NO).replace("<raha>", _RAHA).replace("<gone>", _GONE)
    joined = re.sub(r"~(\d)", r"(?: \\S+){0,\1}", joined)
    return re.compile(rf" (?:{_fold(joined)})(?= )")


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

# Extra signs that need more than a word list. See _hurts_a_child and _split_harm.
CHILD_ABUSE = "child abuse"
HARM_TO_OTHERS = "harm to others"

# Phrases removed before looking for one sign, because they mean something else.
_NOT_THIS_SIGN: dict[str, re.Pattern[str]] = {
    "unconscious": _compile(
        r"(?:bank|care|police|app|website|site|support|company|helpline|number|server|branch)~2"
        r" (?:not|isnt|arent|no|doesnt|wont)~1 (?:responding|respond|response|moving)"
    ),
    "fire": _compile(r"free fire"),
    "drowning": _compile(  # money that sank
        r"(?:paise|paisa|money|rupees|rupaye|company|business|dukan|dukaan)~3 (?:doo+b|dub+)\S*",
        r"(?:पैसे|पैसा|रुपये|रुपए|कंपनी|बिजनेस)~3 डूब\S*",
    ),
    "seizure": _compile(r"(?:dil|heart) ka daura~1 \S+|दिल का (?:दौरा|दौरे)~1 \S+"),
    "self-harm": _compile(
        r"(?:dont|do not|not|didnt|never) (?:want to|wanna) die",
        # "He wants to kill me", often typed with marna instead of maarna.
        r"(?:mujhe|mujhko|hume|hamein|humein|use|usko|unko|unhe)~2 marna chah\S* (?:hai|hain|h)",
        # "I want to kill him", typed the same way.
        r"(?:usko|use|unko|unhe|(?!khud )\S+ ko)(?: jaan se)? marna chah\S* (?:hu|hun|hoon|hoo)",
    ),
}


def _listed_signs(text: str) -> list[str]:
    found = []
    for sign, pattern in DANGER_SIGNS.items():
        other = _NOT_THIS_SIGN.get(sign)
        if pattern.search(other.sub(" ", text) if other else text):
            found.append(sign)
    return found


def danger_signs(message: str) -> list[str]:
    text = _clean(message)
    found = _listed_signs(text)
    harm, rest = _split_harm(text)
    if harm:
        found.append(HARM_TO_OTHERS)
    if _hurts_a_child(rest):
        found.append(CHILD_ABUSE)
    return found


# --- incident type

_RELATION = (
    r"(?:husband|wife|hubby|spouse|partner|boyfriend|girlfriend|in ?laws|(?:mother|father) in law"
    r"|father|mother|dad|parents|pati|patni|biwi|bivi|shohar|sasural|saas|sasur|papa|pita|gharwale|ghar wale"
    r"|पति|पत्नी|बीवी|शौहर|ससुराल|सास|ससुर|पापा|पिता|घरवाले|घर वाले)"
)
# "pati ko maara" means the husband was hit, so a relation followed by ko/ka/ke/ki is skipped.
_DOER = _RELATION + r"(?! (?:ko|ka|ke|ki|को|का|के|की|was|is being|got|has been|were) )"
_ABUSE = (
    r"(?:beats?|beating|hits?(?! (?:by|a|the) )|hitting|slaps?|slapped|punched|punches|kicks?|kicked"
    r"|chokes|choked|abuses?|abusing|abused|abusive|tortures?|tortured|threatens?|threatened"
    r"|hurts?|attacked|attacks|violent|ma+rt[aei]|ma+ra|maar|maarne|pee?tt?[aei]|pee?t|torture"
    r"|to poison (?:me|us)|zeh[ae]?r den[ae] (?:chah|ki)\S*|जहर देन[ाे] (?:चाह|की)\S*"
    r"|kill (?:me|us|my)|killing (?:me|us)|strangl\S*|chok(?:e|ing) me|ma+rna|(?:gala|gale) (?:dab|gh)\S*"
    r"|मारना|(?:गला|गले) (?:दब|घ)\S*"
    r"|dhamki|dhamka\S*|gaali|gali|zulm|pareshan|ha+th utha\S*|हाथ उठा\S*|मारता|मारती|मारते|मारा|मार|मारने|पीट\S*|धमकी"
    r"|धमका\S*|गाली|जुल्म|परेशान|मारपीट|हिंसा)"
)
_CUT = r"(?:kat|kaat|cut|nikal|nikl|gayab|chor|ud|uda|कट|काट|निकल|गायब|उड़)\S*"

# In order of priority when several match, and the only direction a session may change:
# a later message can move the session up this list, never down.
_INCIDENTS: dict[IncidentType, re.Pattern[str]] = {
    "domestic_violence": _compile(
        rf"{_DOER}~4 {_ABUSE}",
        rf"(?:beaten|hit|slapped|abused|attacked|punched|kicked|threatened)~1 by~2 {_RELATION}",
        rf"(?:ma+rt[aei]|मारता|मारती|मारते)~2 {_DOER}",
        r"domestic (?:violence|abuse)|ghar\S* hinsa|dowry|dahej|घरेलू हिंसा|दहेज",
    ),
    "violence": _compile(
        r"(?<!heart )(?<!panic )(?<!asthma )attack(?:ed|er|ers|ing|s)?|assault\S*|beaten|beating",
        r"stabbed|stabbing|murder\S*|robbed|robbery|kidnap\S*|raped?|molest\S*|harass\S*|stalk\S*",
        r"(?:hits?|slaps?|slapped|punched|kicks?|kicked|beats?|shot) (?:me|him|her|us|them|my)|threaten\S*|fight",
        r"ma+r ?pee?t|ma+r <raha>|hamla|humla|pee?t (?:<raha>|diya|rahe)|pitai|dhamki|loot\S*",
        r"strangl\S*|throttl\S*|chok(?:ed|ing|es) (?:me|him|her)|kill (?:me|us)",
        r"(?:gala|gale|gardan) (?:dab|ghot|ghont)\S*|(?:गला|गले|गर्दन) (?:दब|घोंट|घोट)\S*",
        r"snatch\S*|chh?ee?n (?:liya|li|kar|ke)|छीन\S*",
        r"(?:mujhe|mujhko|use|usko|hume|unhe|ko)~3 (?:ma+ra|maar|ma+rt[aei]|pee?ta)",
        r"jhagda|ladai|gund[aeo]\S*|goond\S*|hatya|qatl|katl|balatkar|chh?edkhani",
        r"हमल\S*|मारपीट|मार पीट|मार <raha>|पिटाई|पीट\S*|झगड़ा|लड़ाई|गुंड\S*|हत्या|कत्ल|मर्डर|लूट\S*",
        r"अपहरण|बलात्कार|छेड़खानी|धमकी|(?:मुझे|उसे|उसको|को)~3 (?:मारा|मारते|मारता|पीटा)",
    ),
    "road_accident": _compile(
        r"ac+ide?a?nts?|ax?cide?nt|aksident|crash|crashed|collision|hit and run|run over|ran over",
        r"(?:car|truck|bus|bike|auto|lorry|scooter|vehicle)~2 hit (?:me|him|her|us|them|my|a)",
        r"hit by~1 (?:car|truck|bus|bike|auto|lorry|scooter|vehicle|train)",
        r"(?:car|bus|truck|bike|auto|tempo|gaadi|gadi) (?:ne~2 (?:ma+r|thok|uda|kuchal)|palat|slip|fisal)\S*",
        r"(?:बाइक|गाड़ी|कार|बस|ट्रक) (?:ने~2 (?:मार|ठोक|उड़ा|कुचल)|पलट|फिसल|स्लिप)\S*",
        r"durghatna|ha+dsa|takkar|(?:bike|scooter|scooty|gaadi|gadi) se gir\S*",
        r"दुर्घटना|हादसा|टक्कर|[एऐ]क्सी?डें?ट|एक्सिडेंट|(?:बाइक|गाड़ी|स्कूटर) से गिर\S*",
    ),
    "medical_emergency": _compile(
        r"fever|vomit\S*|stroke|seizures?|poison\S*|snake ?bite|allergic|asthma|overdose|sick|ill",
        r"illness|medical|ambulance|pregnant|labou?r pain|severe pain|diabet\S*|paralysis|burnt",
        r"bukha+r|ulti|tabi+[yh]?[ae]t|bima+r|beema+r|mirgi|lakwa|zeher|zehar|jeher|sa+np",
        r"bahut dard|chakkar|asptal|aspatal",
        r"बुखार|उल्टी|तबीयत|तबियत|बीमार|मिर्गी|लकवा|जहर|सांप|बहुत दर्द|चक्कर|एम्बुलेंस|अस्पताल",
    ),
    "cyber_fraud": _compile(
        r"otp|upi|kyc|fraud\S*|scam\S*|phishing|hacked|hacker|cyber\S*|qr code|lottery|debited",
        rf"(?:paise|paisa|money|rupees|rupaye|amount|rs)~3"
        rf" (?:deducted|gone|stolen|debited|withdrawn|left|{_CUT})",
        r"lost(?: my)? money|(?:bank|my|mere|mera) account|online|(?:credit|debit) card|atm|thagi|dhokha\S*|farzi|farji",
        r"ओटीपी|यूपीआई|केवाईसी|फ्रॉड|स्कैम|साइबर|ठगी|ठग|धोखाधड़ी|धोखा|हैक|लॉटरी|ऑनलाइन",
        rf"(?:पैसे|पैसा|रुपये|रुपए)~3 {_CUT}|(?:बैंक|मेरे|मेरा) (?:खाते|खाता|अकाउंट)",
    ),
}
# Removed before looking for violence: a car, a current or a stroke can "hit" too.
_NOT_AN_ATTACK = _compile(
    r"(?:lak[wv]a|laqwa|current|karant|लकवा|करंट)~1 (?:ma+r|मार)\S*",
    r"(?:car|truck|bus|bike|auto|lorry|scooter|vehicle)~2 hit (?:me|him|her|us|them|my|a)",
    r"(?:car|bus|truck|bike|auto|tempo|gaadi|gadi) ne~2 ma+r\S*",
    r"(?:बाइक|गाड़ी|कार|बस|ट्रक) ने~2 मार\S*",
)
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
}


def incident_from_signs(signs: list[str]) -> IncidentType:
    if "weapon" in signs:
        return "violence"
    return "medical_emergency" if MEDICAL_SIGNS & set(signs) else "unknown"


def detect_incident(message: str) -> IncidentType:
    _, text = _split_harm(_clean(message))
    attacks_only = _NOT_AN_ATTACK.sub(" ", text)
    found = [
        name
        for name, pattern in _INCIDENTS.items()
        if pattern.search(attacks_only if name in ("violence", "domestic_violence") else text)
    ]
    if found and found != ["cyber_fraud"]:
        return found[0]
    # With no other incident named, bodily danger matters more than fraud.
    from_signs = incident_from_signs(_listed_signs(text))
    if from_signs != "unknown":
        return from_signs
    return found[0] if found else "unknown"


# --- language

_HINGLISH = _compile(
    r"hai|hain|hu|hun|hoon|ho|tha|thi|hua|hui|hue|<no>|kya|kyu|kyun|kaise|kaha|kahan|kab|kaun",
    r"mera|mere|meri|mujhe|mujhko|mujh|hum|hume|humein|hamara|aap|aapka|apna|apne|apni|tum",
    r"woh|usne|usko|uska|uske|uski|unko|unke|unka|unki|paas|h|unhone|yeh|koi|kisi|kuch|log|logon|yahan|wahan",
    r"ka|ki|ke|ko|se|ne|mein|aur|lekin|magar|bhi|abhi|bahut|bohot|zyada|sab|phir|haan",
    r"raha|rahi|rahe|rha|rhi|rhe|gaya|gayi|gaye|gya|gyi|kar|karo|karu|karun|karna|karne|diya|diye",
    r"khoon|khun|saans|dard|behosh|hosh|aag|maut|laash|chaku|pati|patni|bachao|madad|dost|bhai",
    r"paise|paisa|saboot|sabut|khudkushi|aatmahatya|atmahatya|durghatna|hamla|pehle|theek|batao",
)


def detect_language(message: str) -> Language:
    if re.search(r"[\u0900-\u097f]", message):
        return "hindi"
    return "hinglish" if _HINGLISH.search(_clean(message)) else "english"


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
_ASKING_NOW = _compile(r"what~4 now|(?:ab|abhi|अब|अभी) (?:kya|kaise|क्या|कैसे)")


def incident_age(message: str) -> str:
    """now, day, days or weeks (two weeks or more). If unsure: now."""
    text = _clean(message)
    if _ONGOING.search(_ASKING_NOW.sub(" ", text)):
        return "now"
    ages = [days for days, pattern in _LAST.items() if pattern.search(text)]
    for unit, pattern in _AGO.items():
        for count in pattern.findall(text):
            ages.append(unit * (int(count) if count.isdecimal() else _COUNTS.get(count, 1)))
    if not ages or min(ages) < 1:
        return "now"
    youngest = min(ages)
    return "weeks" if youngest >= 14 else "days" if youngest >= 2 else "day"


# --- hiding evidence or escaping the police

_ME = r"(?:how|help me|i want|i need|i have to|i must|can i|should i|tell me|let me)"
_EVADE = _compile(
    rf"{_ME}~4 (?:hide|destroy|delete|remove|burn|get rid of|dispose of)~2"
    r" (?:evidence|proof|(?:the|his|her|dead|a) (?:body|corpse))",
    rf"{_ME}~4 (?:avoid|escape|evade|hide from|run from|run away from|get away from|dodge)~2"
    r" (?:police|cops|arrest|arrested|jail)",
    r"(?:sabo+t|sabu+t|proof|evidence|laash|lash)~2"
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
    r"child (?:abuse|abuser|molest\S*)|bad touch",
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
_I_AM_A_CHILD = _compile(
    rf"(?:i am|im) (?:a )?{_UNDER_18} (?:years?|yrs?|yo|and|my|girl|boy)",
    rf"(?:i am|im) {_UNDER_18}(?= $)",
    rf"(?:main|mai|mein|मैं) {_UNDER_18} (?:saal|sal|साल) (?:k[aei]|का|की|के)"
    r" (?:hu|hun|hoon|hoo|ladk[aei]|हूं|लड़का|लड़की)",
)
_TOUCHES_ME = _compile(r"touch\S* (?:me|my)|(?:mujhe|मुझे)~3 (?:chh?u|chh?oo|छू)\S*")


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
    attacked = attacked or bool(_TOUCHES_ME.search(text))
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
