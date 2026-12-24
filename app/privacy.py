"""Hide personal numbers and codes before any text could leave the server. Must not import FastAPI.

app/core.py uses it for each message that goes to the AI.

IT DOES NOT CATCH names, home addresses, places or map positions. It also misses numbers in a form that is not
handled here, such as Hindi words for 11 to 99, or a phone number with other words in the middle. So masked text
is still private: never log or store it.

Digits are read in any script, as words ("nine eight") and with spaces or dashes between them. A long number of
an unknown kind is hidden too. Helplines, amounts, ages, dates and times stay.
"""

import re
import unicodedata
from collections.abc import Iterator
from dataclasses import dataclass

from app.contacts import ALL_CONTACTS

HELPLINES = frozenset(contact.number for contact in ALL_CONTACTS)
Span = tuple[int, int, str]  # start, end, label


# --- reading the message
#
# "plain" is the message in lower case, with all digits as 0-9 and without invisible characters.
# places[i] is the position in the message of plain[i].


def _plain(sign: str) -> str:
    if unicodedata.category(sign) in ("Cf", "Me", "Mn") and not "\u0900" <= sign <= "\u097f":
        return ""
    if sign.isdigit():
        return str(unicodedata.digit(sign))
    if unicodedata.category(sign) == "Pd":
        return "-"
    if sign.isspace():
        return " "
    for simple in (unicodedata.normalize("NFKC", sign).lower(), sign.lower()):
        if len(simple) == 1:
            return simple
    return sign


def _read(message: str) -> tuple[str, list[int]]:
    kept = [(plain, place) for place, sign in enumerate(message) if (plain := _plain(sign))]
    return "".join(plain for plain, _ in kept), [place for _, place in kept]


# --- codes with letters

_BEFORE, _AFTER = r"(?<![a-z0-9])", r"(?![a-z0-9])"
_AT, _DOT = r"(?: ?@ ?| ?[(\[]at[)\]] ?| at )", r"(?:\.| ?[(\[]dot[)\]] ?| dot )"
_ENDING = r"(?:com|in|org|net|edu|gov|co|info|io|me)"
_EMAIL = re.compile(
    rf"[\w.+-]{{1,64}}(?: dot \w{{1,30}}){{0,3}} ?@ ?[\w-]{{1,60}}(?:\.[\w-]{{1,30}}){{1,4}}"
    rf"|{_BEFORE}[\w.+-]{{1,64}}(?: dot \w{{1,30}}){{0,3}}{_AT}[\w-]{{1,60}}{_DOT}{_ENDING}(?:{_DOT}{_ENDING})?{_AFTER}"
)
_BANK_HANDLE = r"(?:ok\w{3,8}|ybl|ibl|axl|paytm|pt\w{2,5}|upi|apl|yapl|sbi|icici|hdfcbank|axisbank|kotak|airtel|freecharge)"
_UPI = re.compile(rf"[\w.-]{{2,64}}(?:@[a-z][a-z0-9]{{1,20}}| ?@ ?{_BANK_HANDLE}){_AFTER}")
_IFSC = re.compile(rf"{_BEFORE}[a-z]{{4}}(?:0[a-z0-9]{{6}}|[ -]0\d{{6}}){_AFTER}")
_PAN = re.compile(rf"{_BEFORE}[a-z]{{3}}[abcfghjlpt][a-z]-?\d{{4}}-?[a-z]{_AFTER}")
_SPACED_PAN = re.compile(rf"{_BEFORE}(?:[a-z][ -]?){{5}}(?:\d[ -]?){{4}}[a-z]{_AFTER}")
_PAN_WORD = re.compile(r"(?<![a-z])pan(?![a-z])|पैन")
_ID = re.compile(rf"{_BEFORE}(?:[a-z]|[a-z]{{3}})\d{{7}}{_AFTER}")  # passport, voter card
_STATE = (
    r"(?:a[nprs]|br|cg|ch|d[dln]|g[aj]|h[pr]|j[hk]|k[al]|l[ad]|m[hlnpz]|nl|o[dr]|p[by]|rj|sk|t[gnrs]|u[akp]|wb)"
)
_VEHICLE = re.compile(
    rf"{_BEFORE}{_STATE}-?\d{{1,2}}-?[a-z]{{1,3}}-?\d{{1,4}}{_AFTER}|{_BEFORE}\d\d[ -]?bh[ -]?\d{{4}}[ -]?[a-z]{{1,2}}{_AFTER}"
)
_SPACED_VEHICLE = re.compile(rf"{_BEFORE}{_STATE}[ -]?\d{{1,2}}[ -]?[a-z]{{1,2}}[ -]?[a-z]{{0,2}}[ -]?\d{{1,4}}{_AFTER}")
# Small letters with spaces: only states whose code is not a word, and never "am" or "pm".
_SPACED_SMALL_VEHICLE = re.compile(
    rf"{_BEFORE}(?:hr|dl|mh|pb|rj|gj|tn|wb|hp|jh|jk|cg|ch|od|kl|mp)[ -]?\d{{1,2}}[ -]?(?![ap]m )[a-z]{{1,2}}[ -]?[a-z]{{0,2}}[ -]\d{{4}}{_AFTER}"
)
_HINDI_STATE = (
    r"(?:डीएल|एचआर|यूपी|एमएच|पीबी|आरजे|यूके|एमपी|जीजे|केए|केएल|टीएन|टीएस|एपी|डब्ल्यूबी|बीआर|जेएच|जेके|एचपी|सीजी|सीएच|ओडी|एएस|जीए)"
)
_HINDI_VEHICLE = re.compile(rf"{_HINDI_STATE}[ -]?\d{{1,2}}[ -]?[\u0900-\u097f]{{1,12}}[ -]?\d{{1,4}}(?!\d)")


def _codes(message: str, plain: str, places: list[int]) -> Iterator[Span]:
    for pattern, label in (
        (_EMAIL, "EMAIL"), (_UPI, "UPI"), (_IFSC, "IFSC"), (_PAN, "PAN"), (_VEHICLE, "VEHICLE"), (_HINDI_VEHICLE, "VEHICLE"),
        (_SPACED_SMALL_VEHICLE, "VEHICLE"), (_ID, "ID"),
    ):
        for match in pattern.finditer(plain):
            yield match.start(), match.end(), label
    # With spaces, "up 10 a 2000" can be normal words. So the letters must be capitals, or "PAN" is near.
    for pattern, label in ((_SPACED_PAN, "PAN"), (_SPACED_VEHICLE, "VEHICLE")):
        for match in pattern.finditer(plain):
            original = "".join(message[places[i]] for i in range(match.start(), match.end()))
            named = label == "PAN" and _PAN_WORD.search(plain, max(0, match.start() - 20), match.start())
            if original.isupper() or named:
                yield match.start(), match.end(), label


# --- numbers

_DIGIT_WORDS = {
    word: str(digit)
    for digit, words in enumerate(
        (
            "zero shunya shoonya sifar शून्य जीरो", "one ek एक वन", "two do दो टू", "three teen तीन थ्री",
            "four char chaar चार फोर", "five panch paanch पांच पाँच फाइव", "six chhe che chhah chhai छह छः छे सिक्स",
            "seven saat सात सेवन", "eight aath आठ एट", "nine nau नौ नाइन",
        )
    )
    for word in words.split()
}
_TENS = {word: str(n) for n, word in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
_TEENS = {
    word: str(n)
    for n, word in enumerate(
        "ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(), 10
    )
}
_REPEAT = {"double": 2, "triple": 3, "डबल": 2, "ट्रिपल": 3}
# "98765o4321": a letter o between digits is a zero.
_TOKEN = re.compile(r"\d(?:\d|o(?=\d))*|[a-z]+|[\u0900-\u0963\u0970-\u097f]+")


@dataclass(frozen=True)
class _Part:
    start: int
    end: int
    digits: str
    is_word: bool = False


def _number_parts(plain: str) -> list[_Part]:
    """Every run of digits and every number word."""
    tokens = [(match.start(), match.end(), match.group()) for match in _TOKEN.finditer(plain)]
    parts: list[_Part] = []
    i = 0
    while i < len(tokens):
        start, end, token = tokens[i]
        following = tokens[i + 1][2] if i + 1 < len(tokens) else ""
        i += 1
        if token[0].isdigit():
            parts.append(_Part(start, end, token.replace("o", "0")))
        elif token in _REPEAT and (digit := _DIGIT_WORDS.get(following, following))[:1].isdigit() and len(digit) == 1:
            parts.append(_Part(start, tokens[i][1], digit * _REPEAT[token], True))
            i += 1
        elif token in _TENS:
            unit = _DIGIT_WORDS.get(following, "0")
            has_unit = following in _DIGIT_WORDS and unit != "0"
            parts.append(_Part(start, tokens[i][1] if has_unit else end, _TENS[token] + unit, True))
            i += has_unit
        elif digits := _TEENS.get(token) or _DIGIT_WORDS.get(token):
            parts.append(_Part(start, end, digits, True))
    return parts


# These stay visible. The checks around them keep a piece of a longer number from looking like a date.
_ALONE_BEFORE, _ALONE_AFTER = r"(?<!\d)(?<!\d[ .:/,-])", r"(?![.:/-]?\d)"
_DAY, _MONTH = r"(?:0?[1-9]|[12]\d|3[01])", r"(?:0?[1-9]|1[0-2])"
_CURRENCY = r"(?:rs\.?|inr|rupees?|rupaye|rupay|₹|\$|रु\.?|रुपये|रुपए)"
_STAYS = re.compile(
    rf"{_ALONE_BEFORE}(?:{_DAY}([/.-]){_MONTH}\1(?:\d{{4}}|\d\d)|(?:19|20)\d\d-{_MONTH}-{_DAY}){_ALONE_AFTER}"
    rf"|{_ALONE_BEFORE}(?:[01]?\d|2[0-4])[:.][0-5]\d(?::[0-5]\d)?{_ALONE_AFTER}"
    r"|(?<![\d,])\d{1,3}(?:,\d{2,3})*,\d{3}(?![\d,]*\d)"  # 1,50,000
    rf"|{_CURRENCY} ?\d{{1,8}}(?!\d)(?![ -]\d)|(?<!\d)(?<!\d[ -])\d{{1,8}} ?{_CURRENCY}"
)
_GAP = re.compile(r"[ .\-/()_*+|]{0,12}")
_LIST_GAP = re.compile(r" ?, ?")
_LINK = re.compile(r" (?:and|then|dash|space|aur|phir|fir|और|फिर) ")


def _may_continue(before: str, after: str) -> bool:
    """Across a comma: "9, 8, 7" and "98765, 43210" are one number, "75000, 62500" are two amounts."""
    if len(before) <= 2 and len(after) <= 2:
        return True
    halves = len(before) == len(after) == 5 and before[0] in "6789"
    return halves and not (before.endswith("00") and after.endswith("00"))


def _groups(plain: str, taken: list[tuple[int, int]]) -> Iterator[list[_Part]]:
    """Parts that may belong to one number. A span in taken belongs to something else and is left out."""
    group: list[_Part] = []
    for part in _number_parts(plain):
        if any(start < part.end and part.start < end for start, end in taken):
            if group:
                yield group
            group = []
            continue
        if group:
            between = plain[group[-1].end : part.start]
            one_list = _LIST_GAP.fullmatch(between) and _may_continue(group[-1].digits, part.digits)
            if not (_GAP.fullmatch(between) or _LINK.fullmatch(between) or one_list):
                yield group
                group = []
        group.append(part)
    if group:
        yield group


_PHONE = re.compile(r"(?:0|91|091|0091)?[6-9]\d{9}")
_AADHAAR = re.compile(r"[2-9]\d{11}")
_CARD = re.compile(r"[3-6]\d{12,18}")
_LONG = 9  # a number with this many digits is hidden, whatever it is
_YEAR = re.compile(r"(?:19|20)\d\d")


def _digits(parts: list[_Part]) -> str:
    return "".join(part.digits for part in parts)


def _kind(digits: str) -> str | None:
    for pattern, label in ((_PHONE, "PHONE"), (_AADHAAR, "AADHAAR"), (_CARD, "CARD")):
        if pattern.fullmatch(digits):
            return label
    return None


def _is_harmless(parts: list[_Part]) -> bool:
    """Only helplines, only years, or only round amounts such as "50000 aur 20000"."""
    if _digits(parts) in HELPLINES or all(part.digits in HELPLINES for part in parts):
        return True
    if all(_YEAR.fullmatch(part.digits) for part in parts):
        return True
    return len(parts) > 1 and all(part.digits.endswith("00") for part in parts)


def _long_numbers(parts: list[_Part]) -> Iterator[Span]:
    if not parts or len(_digits(parts)) < _LONG or _is_harmless(parts):
        return
    if label := _kind(_digits(parts)):
        yield parts[0].start, parts[-1].end, label
        return
    # Look for a phone, Aadhaar or card number inside, and judge the rest on its own.
    for first in range(len(parts)):
        found = None
        for last in range(first, min(first + 19, len(parts))):
            if label := _kind(_digits(parts[first : last + 1])):
                found = (last, label)
        if found:
            last, label = found
            yield from _long_numbers(parts[:first])
            yield parts[first].start, parts[last].end, label
            yield from _long_numbers(parts[last + 1 :])
            return
    yield parts[0].start, parts[-1].end, "NUMBER"


# --- numbers that are private because of the word next to them

_FILLER = r"(?:[ .:=#-]|\b(?:is|was|no|number|num|nu|ka|ki|hai|tha|my|mera|the|this|yeh|wala|bank|नंबर|नम्बर|है|था|मेरा)\b)*"
_SECRET_WORD = (
    r"(?:otp|cvv|(?:atm|upi|card|my) pin|mpin|(?:verification|security|login|secret) code|one time password|passcode"
    r"|password|ओटीपी|पासवर्ड|एटीएम पिन)"
)
_ACCOUNT_WORD = r"(?:account|a/c|acc|acct|khata|khaata|खाता|खाते|अकाउंट)"
_SECRET_BEFORE = re.compile(rf"{_SECRET_WORD}{_FILLER}$")
_SECRET_AFTER = re.compile(rf"{_FILLER}{_SECRET_WORD}")
# "otp usko de diya 4829": other words may stand between, but not if the number is money.
_SECRET_NEAR = re.compile(rf"(?:{_SECRET_WORD}|(?<![a-z])pin(?! ?code)|(?<![\u0900-\u097f])पिन(?! ?कोड))(?:[ :]+[^\W\d]+){{0,4}}[ :=#-]*$")
_MONEY_AFTER = re.compile(r"[ .]*(?:rs|rupe|rupay|₹|रु|kat|cut|gay|gaye|nikal|debit|deduct|lost|gone|कट|गए|गये|निकल)")
_ACCOUNT_BEFORE = re.compile(rf"{_ACCOUNT_WORD}{_FILLER}$")


def _named_number(plain: str, group: list[_Part]) -> str | None:
    digits, start, end = _digits(group), group[0].start, group[-1].end
    before, after = plain[max(0, start - 40) : start], plain[end : end + 40]
    if len(digits) >= 6 and _ACCOUNT_BEFORE.search(before):
        return "ACCOUNT"
    if 3 <= len(digits) <= 8 and digits not in HELPLINES:
        if _SECRET_BEFORE.search(before) or (len(digits) >= 4 and _SECRET_AFTER.match(after)):
            return "OTP"
        money = _MONEY_AFTER.match(after) or digits.endswith("00")
        if 4 <= len(digits) <= 8 and not money and _SECRET_NEAR.search(before):
            return "OTP"
    return None


def _find(message: str, plain: str, places: list[int]) -> list[Span]:
    spans: list[Span] = []
    for span in _codes(message, plain, places):
        if all(span[1] <= start or end <= span[0] for start, end, _ in spans):
            spans.append(span)
    taken = [(start, end) for start, end, _ in spans]
    taken += [match.span() for match in _STAYS.finditer(plain)]
    for group in _groups(plain, taken):
        if label := _named_number(plain, group):
            spans.append((group[0].start, group[-1].end, label))
        else:
            spans.extend(_long_numbers(group))
    return sorted(spans)


def visible(message: str) -> str:
    """Without invisible characters, which can hide an instruction. Hindi needs two of them to join letters."""
    return "".join(
        sign for sign in message if sign in "\n\t\u200c\u200d" or unicodedata.category(sign) not in ("Cc", "Cf", "Co", "Cs", "Cn")
    )


def mask(message: str) -> str:
    """The message with personal numbers and codes replaced by labels such as [PHONE]."""
    message = visible(message)  # first, so that nobody can break a number with a character that is removed later
    plain, places = _read(message)
    result, position = [], 0
    for start, end, label in _find(message, plain, places):
        result += [message[position : places[start]], f"[{label}]"]
        position = places[end - 1] + 1
        while position < len(message) and not _plain(message[position]):
            position += 1  # invisible characters that belong to the last digit
    return "".join([*result, message[position:]])
