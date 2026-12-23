"""Who needs help: the user, or someone else? Decided by word rules. Must not import FastAPI.

Brought over from the VeriSahay Basic project. If it is not clear, the answer is "unclear", and the
reply then uses words that fit both.
"""

import re
from collections.abc import Iterable
from typing import Literal

from app.text import words

Who = Literal["self", "other", "unclear"]

_BODY = (
    r"(?:(?:left|right|whole|own|entire) )?(?:breath\S*|chest|heart\S*|fever|pain|asthma|allergy|wound|cut"
    r"|injury|bleeding|throat|neck|hands?|arms?|legs?|foot|feet|fingers?|thumb|head|face|nose|mouth|stomach"
    r"|belly|back|eyes?|lips?|tongue|wrists?|knees?|toes?|blood|pulse|water|labou?r|body|skin|lungs?|side"
    r"|shoulder|ears?|thigh|palm|veins?)"
)
_KE_BODY = (
    r"(?:(?:left|right) )?(?:saans\S*|sans|sas|saas (?:nah|nhi|nai|phool|phul|ruk|band|atak|lene)\S*|dam|dum"
    r"|seen[ae]|chh?aa?ti|dil|gal[ae]|haa?th|pair|paanv|sir|sar|pet|khoon|khun|dhadkan|naak|kaan|aankh\S*"
    r"|ungli\S*|jeebh|mu[nh]+|zubaan|body|tabiyat|kamar|bukhaa?r|dard|chot|ghaa?v|accident|eksident)"
)
_HI_BODY = (
    r"(?:सांस\S*|दम|सीन[ाे]|छाती|दिल|गल[ाे]|हाथ|पैर|पांव|सिर|पेट|खून|धड़कन|नाक|कान|आंख\S*|उंगल\S*|जीभ|मुंह"
    r"|तबीयत|कमर|बुखार|दर्द|चोट|घाव|[एऐ]क्स[ीि]डे(?:ं|न्)ट)"
)
_NOUN_EN = (
    r"(?:father|mother|dad|daddy|mom|mum|mummy|papa|brother|sister|son|daughter|wife|husband|child|children"
    r"|kid|kids|baby|boy|girl|man|men|woman|women|lady|guy|person|people|friend|uncle|aunt|aunty|grand\S+"
    r"|cousin|driver|rider|passenger|patient|victim|stranger|roommate)s?(?: in law)?"
)
_NOUN_HI = (
    r"(?:papa|pita\S*|maa|mummy|bhai\S*|behen|bhen|bahan|behan|didi|dadi|dada|nani|nana|chach[ai]|bet[aei]"
    r"|bac+h+\S*|dost\S*|saheli|pati|patni|biwi|saas(?! (?:nah|nhi|nai|phool|phul|ruk|band|atak|lene))|sasur"
    r"|ladk\S+|aadmi\S*|aurat\S*|buzurg|padosi\S*)"
)
_NOUN_DEV = (
    r"(?:पापा|पिता\S*|मां|मम्मी|भाई|बहन|दीदी|दादी|दादा|नानी|नाना|चाचा|चाची|बेट[ाेी]|बच्च\S*|दोस्त|सहेली|पति"
    r"|पत्नी|बीवी|सास|ससुर|लड़क\S+|आदमी|औरत|बुजुर्ग|पड़ोसी)"
)
_NOUN = f"(?:{_NOUN_EN}|{_NOUN_HI}|{_NOUN_DEV})"
_MY = r"(?:my|our|mer[aei]|hamar[aei]|मेर[ाेी]|हमार[ाेी])"
_OTHER = (
    rf"(?:he|she|they|his|her|hers|him|them|their|hes|shes|theyre|some(?:one|body)|{_NOUN}"
    r"|woh|voh|wo|usk[aeio]|usne|use|unk[aeio]|unhe\S*|unhone|kisi|inko|isko|iski|iska"
    r"|वह|वो|वे|उस\S*|उन\S*|किसी|इसको|इसकी|इसका)"
)
_SELF = (
    rf"(?:i|im|ive|ill|me|myself|we|us|my (?:own )?{_BODY}|mere ko|mujh\S*|muje\S*|mu?jko|hum|hume\S*|hame\S*"
    r"|main(?! (?:road|gate|market|door|bazaar|sadak|switch))|mai?ne|hoon|hun"
    rf"|(?:mer[aei]|hamar[aei]) {_KE_BODY}|मुझ\S*|मेरे को|मैं|मैंने|हमने|हम|हमें|हूं"
    rf"|(?:मेर[ाेी]|हमार[ाेी]) {_HI_BODY})"
)
_MARKER = words(
    rf"(?P<my_other>{_MY} (?:\S+ )?{_NOUN})",
    f"(?P<self>{_SELF})",
    f"(?P<other>{_OTHER})",
    # "My teacher": someone, but the word is not known, so it does not decide.
    r"(?P<unknown>my \S+|mer[aei] \S+|मेर[ाेी] \S+)",
)
# "I found him": the user is only a witness.
_WITNESS = words(
    r"i (?:just |can |have )?(?:saw|see|found|find|think|thought|heard|hear|know|am with|am watching)(?! (?:i|im) )",
    r"im with|help me|tell me|(?:what|how) (?:do|can|should|must) i(?: do)?|can you help me|save (?:him|her|them)",
)
_VEHICLE = words(rf"{_MY} (?:car|bike|scooter|scooty|auto|truck|cycle|gaa?di|कार|बाइक|स्कूटर|गाड़ी)")
# In Hinglish, "me" is another spelling of "mein" (in).
_HINGLISH = words(
    r"hai|hain|ho|k[aeio]|nah(?:i|in)|nhi|rah[aei]|rh[aei]|ga(?:ya|yi|ye|i)|gy[aei]|dard|saans|hua|hui|aur"
)
_ME = words("me")
# "An unconscious man", "bit me", "choking her".
_AFTER = words(
    rf"(?P<self>me|us|my {_BODY})",
    rf"(?P<other>him|them|(?:(?:her|my|a|an|the|his|our) )?(?:(?:old|young|little|small) )?{_NOUN_EN}|her)",
)
_BABY = re.compile(r"(?:the )?(?:baby|bac+h+\S*|बच्च\S*)")
_MY_HEART = words(r"my|mer[ai]|मेर[ाी]")


def _kind(marker: re.Match[str]) -> Who:
    if marker.lastgroup == "unknown":
        return "unclear"
    return "self" if marker.lastgroup == "self" else "other"


def _blank(pattern: re.Pattern[str], text: str) -> str:
    # Same length, so positions stay right.
    return pattern.sub(lambda found: " " + "." * (len(found[0]) - 1), text)


def _near(markers: list[re.Match[str]], text: str, sign: re.Match[str]) -> Who | None:
    if after := _AFTER.match(text, sign.end()):
        return "self" if after["self"] else "other"
    before = [marker for marker in markers if marker.start() < sign.end()]
    if before:
        return _kind(before[-1])
    return _kind(markers[0]) if markers else None


def who_needs_help(text: str, signs: Iterable[tuple[str, re.Pattern[str]]] = ()) -> Who:
    """text must be cleaned. signs: the danger rules to look for.

    If no sign matches, all person words together decide.
    """
    text = _blank(_VEHICLE, _blank(_WITNESS, text))
    if _HINGLISH.search(text):
        text = _blank(_ME, text)
    all_markers = list(_MARKER.finditer(text))
    found: set[Who | None] = set()
    for name, pattern in signs:
        markers = all_markers
        if name == "childbirth":  # the baby is not the one who needs help
            markers = [marker for marker in markers if not _BABY.fullmatch(marker[0].strip())]
        for sign in pattern.finditer(text):
            who = _near(markers, text, sign)
            # "I can't find a pulse" is about someone else.
            if name == "no heartbeat" and who == "self" and not _MY_HEART.search(text):
                who = "other"
            # Nobody writes "unconscious" or "no pulse" about themselves.
            if who is None and name in ("no heartbeat", "unconscious"):
                who = "other"
            found.add(who)
    if not found:
        found = {_kind(marker) for marker in all_markers}
    return (found.pop() or "unclear") if len(found) == 1 else "unclear"
