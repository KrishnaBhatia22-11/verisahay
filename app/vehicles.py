"""Vehicle damage with nobody hurt. Must not import FastAPI. All texts must be cleaned.

Brought over from the VeriSahay Basic project. A message counts as damage only if every word in it
is on a list, so anything unclear stays a road accident.
"""

import re

from app.text import fold, words

_VEHICLE = r"(?:car|bike|scooter|scooty|auto|motorcycle|gaa?di|कार|बाइक|स्कूटर|स्कूटी|ऑटो|मोटरसाइकिल|गाड़ी)"
_THING = (
    r"(?:wall|pole|tree|divider|gate|fence|pillar|railing|pothole|deewar|diwar|divar|khamb[ae]|khambh[ae]|ped"
    r"|दीवार|खंभ[ाे]|पेड़|गेट|डिवाइडर)"
)
_CALM_WORDS = frozenset(
    fold(
        """
        a the my our is are was its it and only just small little minor tiny slight slightly bit some with has
        mera meri mere hamara hamari ka ki ke se mein aur bas sirf thoda thodi sa si halka halki chhota chhoti
        hai hain ho hua hui tha thi gaya gayi gaye gya gyi gai aa aaya aayi raha rahi
        मेरा मेरी मेरे हमारा हमारी का की के से में और बस सिर्फ थोड़ा थोड़ी सा सी हल्का हल्की छोटा छोटी है हैं हो
        हुआ हुई था थी गया गई गयी गए आ आया आई रहा रही
        car bike scooter scooty auto motorcycle gaadi gadi parked new
        wall pole tree divider gate fence pillar railing pothole deewar diwar divar khamba khambe khambha
        khambhe ped hit bumped into takra takraya takrayi takrai of on have got there now
        broken broke cracked crack damaged damage dent dents dented bent scratch scratched scratches
        toot tut toota tooti kharonch pad
        mirror mirrors bumper headlight taillight light lights indicator door doors paint windshield
        windscreen window bonnet number plate glass sheesha shisha darwaza
        कार बाइक स्कूटर स्कूटी ऑटो मोटरसाइकिल गाड़ी दीवार खंभा खंभे पेड़ गेट डिवाइडर टकरा टकराया टकराई टकराकर
        टूट टूटा टूटी डेंट खरोंच पड़ शीशा बंपर लाइट हेडलाइट दरवाज़ा पेंट
        """
    ).split()
)
# Allowed only if the message also says that nobody is hurt.
_ACCIDENT_WORDS = frozenset(fold("accident acident crash had an in minor small ek choti एक्सीडेंट एक्सिडेंट टक्कर").split())
_DAMAGED = words(
    r"broken?|broke|crack(?:ed)?|damaged?|dent(?:s|ed)?|bent|scratch(?:ed|es)?|t(?:oo|u)t(?:a|i)?|kharonch",
    r"टूट[ाी]?|डेंट|खरोंच",
)
_PART = (
    r"(?:bumper|mirror|headlight|taillight|light|indicator|door|paint|windshield|windscreen|window|bonnet"
    r"|number plate|glass)"
)
_ONE_VEHICLE = words(_VEHICLE)
# The vehicle must be what the message is about: "I was hit by a car" is never damage only.
_ABOUT_VEHICLE = words(
    rf"(?<=^ )(?:the {_PART} (?:of |on )?)?(?:(?:my|our|the|a|mer[aei]|hamar[ai]|मेर[ाेी]|हमार[ाी]) )?"
    rf"(?:parked |new )?{_VEHICLE}(?! (?:se|ne|ko|से|ने|को) )"
)
# "Someone hit my parked car": the car was hit, not a person. Riders may still be hurt, so without
# "parked" or a word for damage it stays a road accident.
_SOMEONE_HIT_IT = words(
    rf"(?:some(?:one|body)|another car|a car|kisi ne) (?:just )?(?:hit|bumped(?: into)?|scratched|dented) (?:my|our) (?:parked )?{_VEHICLE}",
    rf"(?:parking (?:mein |me )?)?(?:kisi ne|किसी ने) (?:mer[aei]|hamar[ai]|मेर[ाेी]|हमार[ाी]) {_VEHICLE} (?:k[aei]|का|की|के) {_PART}"
    r" (?:tod|thok|kharonch|तोड़|ठोक) (?:diya|di|दिया|दी)",
    rf"(?:mer[aei]|hamar[ai]|मेर[ाेी]|हमार[ाी]) {_VEHICLE} (?:ko|mein|me|main|को|में) (?:kisi ne|किसी ने) (?:thok|maa?r|ठोक|मार)\S*"
    r"(?: (?:diya|di|दिया|दी))?",
)
_BROKE_A_PART = words(rf"{_PART} (?:tod|kharonch|तोड़) (?:diya|di|दिया|दी)")
_CRASH = words(r"hit|bumped|takra\S*|टकरा\S*")
_CRASH_WITH_THING = words(
    rf"(?:hit|bumped)(?: into)? (?:(?:a|the|my|our) )?(?:small )?{_THING}|{_THING} se takra\S*|{_THING} से टकरा\S*"
)
_SIDE_MIRROR = words(r"(?:side|rear view|left|right) mirror")
_LAMP = words(r"(?:head|tail|back|rear) lights?")

_NOBODY_HURT = words(
    r"(?:nobody|no ?one) (?:is|was) (?:in|inside)(?: it| the car)?|(?:kisi ko|किसी को) (?:lagi|लगी) <no>",
    r"(?:nobody|no ?one|none of us)(?: (?:is|was|got|has been))? (?:hurt|injured)",
    r"(?<=^ )(?:nobody|no ?one|none|(?:kisi ko|koi) (?:bhi )?<no>|(?:किसी को|कोई) (?:भी )?नहीं)(?= $)",
    r"(?:every(?:one|body)|we|i|we all|all)(?: (?:is|are|am))?(?: all)? (?:fine|ok|okay|safe|alright)|im (?:fine|ok|okay|safe)",
    r"(?:no|not|isnt|arent|wasnt|without)(?: any(?:one)?)? (?:injur\S*|hurt)",
    r"(?:kisi ko (?:bhi )?|koi (?:bhi )?)?(?:chot|ghayal) <no>(?: (?:lagi|aayi|aai|hai|hain|hui|hua|h))*",
    r"sab(?: log)? (?:theek|thik|safe|surakshit)(?: hai| hain)?",
    r"(?:(?:किसी को|कोई) (?:भी )?)?(?:चोट|घायल) नहीं(?: (?:लगी|आई|है|हैं|हुआ))*",
    r"सब(?: लोग)? (?:ठीक|सुरक्षित)(?: है| हैं)?",
)
_HURT = words(
    r"hurt\S*|injur\S*|pain\S*|wound\S*|bleed\S*|blood|broke (?:my|his|her)|fell|fractur\S*|swoll\S*|dizzy",
    r"chot|ghayal|dard|zakhm\S*|gir (?:<gone>|pad\S*)|sooj\S*|चोट|घायल|दर्द|जख्म\S*|गिर (?:<gone>|पड़\S*)|सूज\S*",
)
_CHATTER = words(
    r"ok|okay|thanks|thank you|what now|what (?:do|should|can) i do(?: now)?|please help|help",
    r"theek hai|thik hai|shukriya|dhanyavaad|(?:ab )?kya kar(?:u|un|oon)|ठीक है|धन्यवाद|शुक्रिया|(?:अब )?क्या करूं",
)


def says_nobody_hurt(text: str) -> bool:
    return bool(_NOBODY_HURT.search(text)) and not says_hurt(text)


def says_hurt(text: str) -> bool:
    return bool(_HURT.search(_NOBODY_HURT.sub(" ", text)))


def is_chatter(text: str) -> bool:
    return not _CHATTER.sub(" ", text).strip()


def without_hit_vehicle(text: str) -> str:
    """Replace "someone hit my car" with "my car accident", so that it is not read as an attack."""
    return _SOMEONE_HIT_IT.sub(" my car accident ", text)


def _parked_or_damaged(text: str) -> str:
    match = _SOMEONE_HIT_IT.search(text)
    if match and ("parked" in text or _DAMAGED.search(text) or _BROKE_A_PART.search(match[0] + " ")):
        text = _SOMEONE_HIT_IT.sub(" my car damaged ", text)
        text = f" {' '.join(text.split())} "
    return text


def only_damage(text: str) -> bool:
    """True only if the message clearly describes vehicle damage and every other word is calm."""
    calm = _CALM_WORDS
    text = _parked_or_damaged(text)
    if says_nobody_hurt(text):
        text = f" {' '.join(_NOBODY_HURT.sub(' ', text).split())} "
        calm = calm | _ACCIDENT_WORDS
    text = _LAMP.sub(" light", _SIDE_MIRROR.sub(" mirror", text))
    if not _ABOUT_VEHICLE.match(text) or not _DAMAGED.search(text):
        return False
    if len(_ONE_VEHICLE.findall(text)) != 1:  # a second vehicle can have a rider
        return False
    if len(_CRASH.findall(text)) != len(_CRASH_WITH_THING.findall(text)):  # it may have hit a person
        return False
    return calm.issuperset(re.sub(r"\s+", " ", text).split())
