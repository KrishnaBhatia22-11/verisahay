"""Hinglish has no fixed spelling: khoon, khun, khoonn. This writes unusual spellings the way the danger rules know them.
People in a panic also mistype English: "cant breth".

Must not import FastAPI. Every word gets a key that sounds the same in all common spellings. A word with the key of a
known danger word is replaced by it, and words written together are split: "behoshhogaya". The rules read this text in
addition to the original one, so it can only add danger, never hide it.
"""

import re

# The words that the danger rules need, in the spelling that they know.
_KNOWN = """
saans nahin behosh hosh khoon zeher saanp naag chaku talwar current aag doob dooba nadi talab paani marna maarna
chahta chahti chahte hoon zinda zindagi jeena peecha gala gale atak phas phans lakwa mirgi daura daure gas leak accident
aadmi bijli taar gir gira giri sooj neend goliyan goli chhat kood jaunga jaungi machine darwaza tod nabz battery nigal
phenyl dam ghut ghar ghus chor haddi bahar kerosene khatam lunga lungi kaat kalai nas imarat garam tel chehre chehra
dhadkan band train aage bachcha bachche bachchi hone wala wali delivery dard ulti sugar mareez kaanp kutte kutta bandar
gardan tezaab phenka rape hil munh jhaag honth neela neele neeli cylinder phat phansi bandook pistol maar maara maarte
maarta peeta pitai seene seena chhati dil haath pair ungli raha rahi rahe gaya gayi gaye liya khud mujhe mera meri
mere mein hai hain kar dab dabe daba jal jala jali jalaa sir sar kuchal takkar durghatna balatkar apaharan khudkushi
aatmahatya bachao behen bhai beti beta papa mummy pati patni dadaji dada dadi nani uth jaag bol ruk paseena chakkar jeebh
allergy adrenaline hospital insulin diabetes seizure dhamki hamla loot kerosin petrol
""".split()
# Everyday words that only look like a danger word.
_LEAVE = frozenset(
    """
    admin bool chatty clay count gram gut lot moon nil quad sine tail teal
    again against dob mar dm jaal attack attacks attacked count create created checker takra takraya needed kitna kitni
    snap need garden rap sun sin son sure sir sear car care core bar bare more mere mail male mall man men mean main mine
    gale goal goalie gel gill girl gear garam gym game gem dam dim dum dom door dear dare deal dil doll dull tale tall tell
    till tar tear tier tour tree true her here hair hire hell hill hall hail hole pair pear pure per peer par pari paper pepper
    pet pat pit pot put pati party pretty nation nice nose noose nurse nus tod toad today tood todo cool could cold gold good
    god guide band bend bond bind bone ban bean bin sans sense saas since seen seem same some sum summer simmer dir dirty dart
    dirt train turn torn tern kind khand kar car cat cut kit kite cute coat court card curd cord liya lie lay law low like look
    luck lock lake leak jail jal jelly jolly july gas guess goose geese age ago egg aage aag ok oak leave live love
    hosh hush hash house horse chor chore chair cheer char chaar choir phat fat fit feet foot fate fight photo pot phas fuss
    dost dosti dust test taste toast text chai chat chit cheat sheet shot chot chaat chhat bandar border brother
    bahar bihar bhar bara bada bade badi body beauty buddy bed bad bid bat bath both boot boat bet beta beti better butter bottle battle
    nadi nadia needy node india hindi handy hand hundred hunger goli gully gola sona sone soya soy sari sorry story store star
    """.split()
)
_ENDINGS = ("jaunga", "jaungi", "nahi", "nahin", "hogaya", "hogayi", "hogya", "gaya", "gayi", "gaye", "gya", "gyi", "gai", "raha", "rahi", "rahe", "rha", "rhi", "rhe", "liya", "lia", "khaliya", "li", "lee", "kar", "ra", "ri", "re")
_ENDING_WORDS = {"hogaya": "ho gaya", "hogayi": "ho gayi", "hogya": "ho gaya", "gya": "gaya", "gyi": "gayi", "gai": "gayi", "rha": "raha", "rhi": "rahi", "rhe": "rahe",
                 "lia": "liya", "lee": "li", "ra": "raha", "ri": "rahi", "re": "rahe"}
# Short forms and loanwords whose usual misspellings sound different. They are read as whole words only.
_WHOLE_WORDS = {
    "karant": "current", "karent": "current", "curent": "current", "seney": "seene", "sinay": "seene",
    "zehar": "zeher", "zaher": "zeher", "jahar": "zeher", "jehar": "zeher", "lg": "lag", "lga": "laga", "pd": "pad",
    "gla": "gala", "dba": "daba", "ra": "raha", "ri": "rahi", "re": "rahe", "krra": "kar raha", "lee": "li", "gai": "gayi", "vala": "wala", "vale": "wale",
    "finail": "phenyl", "finayl": "phenyl", "finyl": "phenyl", "phenayl": "phenyl", "phinail": "phenyl",
    "silendar": "cylinder", "silinder": "cylinder", "slinder": "cylinder", "batri": "battery", "baitery": "battery",
    "masin": "machine", "mashin": "machine", "kirosin": "kerosene", "kerosin": "kerosene", "leek": "leak", "lik": "leak",
    # Typed in a panic
    "cnt": "cant", "snak": "snake", "somone": "someone", "sumone": "someone", "comming": "coming", "upstares": "upstairs", "puls": "pulse",
    "pils": "pills", "pilss": "pills", "ambulence": "ambulance", "ambulans": "ambulance", "embulance": "ambulance", "ambulanc": "ambulance",
    "droping": "drooping", "beosh": "behosh", "bhosh": "behosh", "behos": "behosh", "ni": "nahi", "nai": "nahi", "kidnaped": "kidnapped", "brok": "broke", "al": "all",
    "बेहोस": "बेहोश", "बेहोशश": "बेहोश", "बेओश": "बेहोश", "खुन": "खून", "जेहर": "जहर", "शांस": "सांस", "सांश": "सांस", "करेंट": "करंट", "एक्सिडेंड": "एक्सीडेंट",
}
# English danger words. One wrong, missing, extra or swapped letter is corrected, but never the first letter.
_ENGLISH = """
breath breathe breathing bleeding blood unconscious heart attack seizure choking suicide poison waking collapsed fainted drowning
burning stabbed stuck throat chest swallowed stroke electric strangling overdose responding knife
""".split()
# Real words that are one letter away from these. Found by comparing the list with an English dictionary.
_REAL_WORDS = frozenset(
    """
    breach breaching breadth breaths breathed breather breathes breathy bleeping blending breeding blond bloods bloody bloom bloop brood
    hart hear heard hears hearth hearts hearty heat attach attacks seizures coking cooking suicides poisons prison poisson
    wading waging waling walking waning waring waving waxing collapse collapses downing droning drowsing feinted fainter flinted
    burping burying burling bunting stabled stubbed swabbed slabbed stabber shuck stack stick stock struck stunk suck threat throats throaty
    cheat chests chert chet chets crest shallowed sallowed swallower stoke strike strobe strode stroked stroker strokes strove electrics
    chess chesty scabbed wating straggling overdoes overdone overdosed overdoses knifed knifes
    """.split()
)
_SOUNDS = (
    ("chh", "ch"), ("ph", "f"), ("bh", "b"), ("dh", "d"), ("gh", "g"), ("kh", "k"), ("th", "t"), ("jh", "j"), ("sh", "s"), ("ck", "k"), ("q", "k"), ("w", "v"), ("z", "j"),
    ("ee", "i"), ("oo", "u"), ("ou", "u"), ("ey", "e"), ("ay", "e"), ("ai", "e"), ("ae", "e"), ("ao", "o"), ("au", "o"), ("y", "i"),
)


def sound_of(word: str) -> str:
    """The same key for zeher, zehar and jahar: no doubled letters, no "a", no nasal n before p, s or k."""
    for spelling, sound in _SOUNDS:
        word = word.replace(spelling, sound)
    word = re.sub(r"c(?!h)", "k", word)
    word = re.sub(r"(?<=[ie])n$|(?<=[a-z])h$|n(?=[fjkps])|m(?=p$)", "", word)
    word = word[:1] + word[1:].replace("a", "")
    return re.sub(r"(.)\1+", r"\1", word)


_BY_SOUND: dict[str, str] = {}
for _word in _KNOWN:
    _BY_SOUND.setdefault(sound_of(_word), _word)
_BY_LETTERS: dict[str, str] = {}
for _word in _KNOWN:
    _BY_LETTERS.setdefault(re.sub(r"(.)\1+", r"\1", _word), _word)


def _one_mistake(word: str) -> set[str]:
    letters = "abcdefghijklmnopqrstuvwxyz"
    cuts = [(word[:i], word[i:]) for i in range(1, len(word) + 1)]
    added = {start + letter + end for start, end in cuts for letter in letters}
    changed = {start + letter + end[1:] for start, end in cuts if end for letter in letters}
    missing = {start + end[1:] for start, end in cuts if end}
    swapped = {start + end[1] + end[0] + end[2:] for start, end in cuts if len(end) > 1}
    return (added | changed | missing | swapped) - {word}


_TYPOS = {typo: word for word in _ENGLISH for typo in _one_mistake(word) if typo not in _REAL_WORDS and typo not in _ENGLISH}
_SHORTEST = 3  # a key of one or two letters fits too many words
_IS_KNOWN = frozenset(_KNOWN)


def _known(word: str) -> str | None:
    if word in _IS_KNOWN:
        return word
    if not word.isascii():
        return _WHOLE_WORDS.get(word)
    if word in _LEAVE or not word.isascii() or not word.isalpha():
        return None
    if found := _WHOLE_WORDS.get(word) or _TYPOS.get(word) or _BY_LETTERS.get(re.sub(r"(.)\1+", r"\1", word)):
        return found  # "gass" and "galaa": only a letter written twice
    sound = sound_of(word)
    return _BY_SOUND.get(sound) if len(sound) >= _SHORTEST else None


def _respell_word(word: str) -> str:
    if found := _known(word):
        return found
    if len(word) > 5 and word not in _LEAVE and word.isascii():
        for ending in _ENDINGS:
            if word.endswith(ending) and (start := _known(word.removesuffix(ending))):
                return f"{start} {_ENDING_WORDS.get(ending, ending)}"
    return word


def respell(text: str) -> str:
    """text must be cleaned."""
    return f" {' '.join(_respell_word(word) for word in text.split())} "
