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
    # An emoji may be a sign of danger, so it stays as one unknown word at the end.
    emoji = any(unicodedata.category(sign) == "So" and sign not in _CALM_EMOJI for sign in text)
    text = fold(text.lower())
    text = re.sub("['’‘`\u200b-\u200d]", "", text)
    text = re.sub(r"[^a-z0-9\u0900-\u0963\u0966-\u097f]+", " ", text)
    text = re.sub(r"([a-z])\1{2,}", r"\1\1", text)  # khoooon -> khoon
    return f" {text.strip()} " + ("emoji " if emoji else "")


def words(*patterns: str) -> re.Pattern[str]:
    joined = "|".join(patterns)
    joined = joined.replace("<no>", _NO).replace("<raha>", _RAHA).replace("<gone>", _GONE)
    joined = re.sub(r"~(\d)", r"(?: \\S+){0,\1}", joined)
    return re.compile(rf" (?:{fold(joined)})(?= )")
