"""Text cleaning and pattern building, shared by all rule files. Must never log message text.

How matching works: the message is cleaned to words with one space between them, and every
pattern must start and end at a space. This gives whole-word matching in every script. Regex \\b
is not used, because it breaks Hindi words at vowel signs.

Pattern shorthand: ~3 means "up to 3 other words", and <no> means "not" in Hindi or Hinglish.
"""

import re
import unicodedata

_NO = r"(?:nah(?:i+|in|ee|een)|nhi|nhin|nai|नहीं|नही|नहि)"
_RAHA = r"(?:rah[aei]|rh[aei]|रहा|रही|रहे)"
_GONE = r"(?:gay[aei]|gy[aei]|gai|gye|गया|गयी|गई|गए|गये)"
_CALM_EMOJI = "👍🙏👌"


def fold(text: str) -> str:
    """Treat spelling twins as equal: ख़ून/खून, साँस/सांस, बन्दूक/बंदूक."""
    text = unicodedata.normalize("NFKD", text).replace("\u093c", "")
    return text.replace("\u0901", "\u0902").replace("न्द", "ंद")


def clean(text: str) -> str:
    emoji = False
    if not text.isascii():  # plain English letters have no emoji and nothing to fold, and this step is slow
        # An emoji may be a sign of danger, so it stays as one unknown word at the end.
        emoji = any(unicodedata.category(sign) == "So" and sign not in _CALM_EMOJI for sign in text)
        # Accents and invisible characters must not split a word: "brea\u00adthing" is "breathing".
        text = "".join(sign for sign in fold(text) if unicodedata.category(sign) != "Cf")
    text = text.lower()
    text = re.sub("['’‘`\u0300-\u036f]", "", text)
    text = re.sub(r"[^a-z0-9\u0900-\u0963\u0966-\u097f]+", " ", text)
    text = re.sub(r"([a-z])\1{2,}", r"\1\1", text)  # khoooon -> khoon
    return f" {text.strip()} " + ("emoji " if emoji else "")


def words(*patterns: str) -> re.Pattern[str]:
    joined = "|".join(patterns)
    joined = joined.replace("<no>", _NO).replace("<raha>", _RAHA).replace("<gone>", _GONE)
    joined = re.sub(r"~(\d)", r"(?: \\S+){0,\1}", joined)
    return re.compile(rf" (?:{fold(joined)})(?= )")


# Chat spelling drops the vowels inside a word: krta = karta, ghr = ghar, mn = mann.
_OFTEN_SHORTENED = """
marna marne marta marti mar maar mann man karna karne karta karti karte karke kar karu karun ghar khatam
nahi nahin raha rahi rahe gaya gayi gaye kuch khud khoon dard behosh zindagi jindagi zinda bahut sab
mujhe mujhse tumhe usko uska uski mera meri mere pati patni bachcha bacche bachche bete beti behen bhai
dost laga lagi lage lagta lagti lagte rehta rehti rehna hota hoti hain hun hoon hu par pe chahta chahti sakta sakti
jana jata jati girna gir gira giri pada padi pata band sans saans haath hath pair sir pet kamra kam
problem please because about people someone really want
""".split()
_SHORT = {"h": "hai", "hn": "hain", "m": "main", "mai": "main", "k": "ke", "yr": "yaar", "u": "you", "ur": "your"}


def _without_inner_vowels(word: str) -> str:
    inner = re.sub("[aeiou]", "", word[1:-1])
    short = word[0] + inner + word[-1]
    return re.sub(r"([a-z])\1", r"\1", short)


for _word in reversed(_OFTEN_SHORTENED):  # the first word in the list wins
    _short = _without_inner_vowels(_word)
    if _short not in (_word, "bhi"):  # "bhi" is a word of its own: "also"
        _SHORT[_short] = _word


def expand(text: str) -> str:
    """Write shortened chat words in full. text must be cleaned."""
    return f" {' '.join(_SHORT.get(word, word) for word in text.split())} "
