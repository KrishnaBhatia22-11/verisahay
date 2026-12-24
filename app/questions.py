"""Which follow-up question was asked, and whether a message answers it. Must not import FastAPI.

Only labels are kept, never the answer text. An answer counts only if it is clear. If it is not, the
result is "unclear", which never lowers the urgency. All texts must be cleaned.
"""

from typing import Literal

from app import vehicles
from app.text import words

Question = Literal[
    "awake", "company", "on_phone", "safe_place", "safe_to_chat", "child_safe", "feeling_safe",
    "money_time", "what_happened", "anyone_hurt", "heavy_bleeding", "object_stuck",
    # first aid guides
    "can_cough", "under_one", "baby_breathing", "burn_size", "how_long", "what_swallowed", "breathing_normally", "power_off",
    "everyone_out", "out_of_water", "when_started", "airway", "talking_normally", "can_swallow",
    "chemical_in_eyes", "what_in_eye", "after_a_hit", "has_inhaler", "bleeding_slows", "battery_or_magnet",
    # a lost child, a witness
    "last_seen", "danger_now",
]
Answer = Literal["yes", "no", "unclear"]
# Not yes-or-no questions. They are asked once, and the danger rules read the answer.
OPEN: frozenset[Question] = frozenset({"burn_size", "how_long", "what_swallowed", "when_started", "what_in_eye", "last_seen"})
ABOUT_SAFETY: frozenset[Question] = frozenset({"safe_place", "safe_to_chat", "feeling_safe", "child_safe"})

_YES_WORD = r"(?:yes|yeah|yep|yup|haan|han|haa|ha|ji|हां|जी)"
_NO_WORD = r"(?:no|nope|nah|not|<no>|na|ना)"
_STARTS_YES = words(rf"(?<=^ ){_YES_WORD}")
_STARTS_NO = words(rf"(?<=^ )(?:(?:ji|जी) )?{_NO_WORD}")
_ANY_YES = words(_YES_WORD)
_ANY_NO = words(_NO_WORD, r"dont|isnt|arent|cant|wont|never|but|lekin|magar|लेकिन|मगर")
_BUT = words(r"but|lekin|magar|लेकिन|मगर")
_UNSURE = words(
    r"not sure|unsure|no idea|(?:dont|do not) know|dunno|idk|maybe|perhaps|probably|i (?:think|guess)|kind of",
    r"sort of|sometimes|pata <no>|<no> pata|shaya?d|शायद",
    r"no (?:problem|worries|thanks)",
)

_NOT_SAFE = words(
    r"(?:not|dont|isnt|never|cant)~2 safe|unsafe|scared|afraid|terrified|in danger",
    r"(?:safe|surakshit|mehfoo?z)~2 <no>|<no>~1 (?:safe|surakshit)|dar (?:lag|rah)\S*|khatr[ae]",
    r"सुरक्षित~2 नहीं|नहीं~1 सुरक्षित|असुरक्षित|डर (?:लग|रह)\S*|खतर[ाे]",
)
_NOT_REALLY = words(
    r"not (?:really|at all|exactly)|bilkul <no>|बिल्कुल नहीं|(?:i am|im) not(?= $)",
)
_SAFE = words(
    r"(?:i am|im|i feel|feeling|we are|he is|she is)~1 safe|safe (?:hu|hun|hoon|hai|hain|feel)",
    r"surakshit (?:hu|hun|hoon|hai|hain|mehsoo?s)|सुरक्षित (?:हूं|है|हैं|महसूस)",
)
_AWAKE = words(r"awake|conscious|hosh (?:mein|me|main) (?:hai|hain|h)|होश में (?:है|हैं)")
_BREATHES = words(r"breathing|saans le <raha>|सांस ले <raha>")
_ALONE = words(r"alone|nobody|no one|akel[aei]|koi <no>|अकेल[ाेी]|कोई नहीं")
_WITH_SOMEONE = words(r"(?:with|beside|near) me|is here|are here|sa+th (?:hai|hain)|साथ (?:है|हैं)")
_NOT_HEAVY = words(
    r"(?:not|isnt)(?: (?:very|too|that|so|really))* (?:heavy|much|a lot)|(?:a )?little|slight\S*|just a bit",
    r"(?:zyada|jyada|heavy|bah?ut|bohot) <no>|thod[ai]|halk[ai]|(?:ज्यादा|बहुत) <no>|थोड़[ाी]|हल्क[ाी]",
    r"(?:bleeding|blood)(?: has| is)? stopped|stopped bleeding|no (?:more )?(?:blood|bleeding)",
    r"(?:khoon|khun|bleeding)(?: ab)? (?:ruk|band ho) <gone>|खून(?: अब)? (?:रुक|बंद हो) <gone>",
)
_NOTHING_STUCK = words(
    r"nothing(?: (?:is|was|in|stuck|inside|there|it))*|(?:not|isnt|no \S+)(?: (?:is|anything|glass))* (?:stuck|inside)",
    r"kuch(?: bhi)? <no>(?:~1 (?:ph?a+n?s|fa+n?s|atak|atk)\S*)?|(?:ph?a+n?sa|fa+n?sa|atka)(?: hua)? <no>",
    r"कुछ(?: भी)? <no>(?:~1 (?:फंस|फस|अटक)\S*)?|(?:फंसा|फसा|अटका)(?: हुआ)? <no>",
)
_TIME = words(
    r"yesterday|today|tonight|last night|(?:this|last|in the|since) (?:morning|afternoon|evening|week|month|night)",
    r"\d+ (?:min\S*|hours?|hrs?|days?|weeks?|months?|ghant\S*|din|hafte|mahine|मिनट|घंट\S*|दिन|हफ्ते|महीने)",
    r"(?:just now|minutes? ago|hours? ago|an hour|half an hour)|\d+ ?(?:am|pm|baje|बजे)",
    r"kal|aaj|subah|sham|shaam|dopahar|raat|abhi abhi|कल|आज|सुबह|शाम|दोपहर|रात|अभी अभी",
    r"(?:ek|do|teen|one|two|three|few|एक|दो|तीन)~1 (?:ghant\S*|din|hafte|mahine|hours?|days?|weeks?|घंट\S*|दिन|हफ्ते|महीने)",
)


_LARGE = words(
    r"(?:very |quite |bah?ut |bohot )?(?:big|large|deep|badi|bad[ae]|gehr[aie]|poor[aei])|face|private parts?|whole|all over|chehr\S*|gupt\S*",
    r"(?:बहुत )?(?:बड़[ाीे]|गहर[ाीे]|पूर[ाीे])|चेहर\S*|गुप्त\S*",
)

# After "under 1 year old?": "no sound" says nothing about the age.
_NOT_ABOUT_AGE = words(
    r"no(?:t|pe)? (?!(?:he|she|they|it|is|hes|shes|its|under|over|older|more|a|the|my|1|one|not|no|baby|child|bigger) )\S+"
    r"|<no> (?!(?:ek|do|teen|bada|badi|bade|wo|woh|vo|1|<no>|ji|एक|दो|तीन|बड़ा|बड़ी|वह|वो|जी) )\S+"
)


def says_large_burn(text: str) -> bool:
    """The answer to "Where is the burn, and how big is it?" """
    return bool(_LARGE.search(text))


def names_a_time(text: str) -> bool:
    return bool(_TIME.search(text))


def says_not_safe(text: str) -> bool:
    return bool(_NOT_SAFE.search(text)) and not _UNSURE.search(text)


def _yes_or_no(text: str) -> Answer:
    if _UNSURE.search(text):
        return "unclear"
    if match := _STARTS_NO.search(text):
        rest = text[match.end() :]
        return "unclear" if _ANY_YES.search(rest) or _BUT.search(rest) else "no"
    if match := _STARTS_YES.search(text):
        return "unclear" if _ANY_NO.search(text[match.end() :]) else "yes"
    return "unclear"


def read_answer(question: Question, text: str) -> Answer:
    """The answer in this message, or "unclear"."""
    plain = _yes_or_no(text)
    if question in ABOUT_SAFETY:
        if says_not_safe(text) or (_NOT_REALLY.search(text) and not _UNSURE.search(text)):
            return "no"
        if _SAFE.search(text) and not (_ANY_NO.search(text) or _UNSURE.search(text)):
            return "yes"
        return plain
    if question == "anyone_hurt":
        if vehicles.says_hurt(text):
            return "yes"
        return "no" if vehicles.says_nobody_hurt(text) and not _UNSURE.search(text) else plain
    if question == "awake":
        both = _AWAKE.search(text) and _BREATHES.search(text)
        return "yes" if both and not (_ANY_NO.search(text) or _UNSURE.search(text)) else plain
    if question == "company" and not _UNSURE.search(text):
        if _ALONE.search(text):
            return "no"
        return "yes" if plain == "unclear" and _WITH_SOMEONE.search(text) else plain
    if question == "under_one" and _NOT_ABOUT_AGE.search(text):
        return "unclear"
    if question == "money_time":
        return "yes" if names_a_time(text) else "unclear"
    if question == "heavy_bleeding":
        return "no" if _NOT_HEAVY.search(text) and not _UNSURE.search(text) else plain
    if question == "object_stuck":
        return "no" if _NOTHING_STUCK.search(text) and not _UNSURE.search(text) else plain
    return "unclear" if question == "what_happened" or question in OPEN else plain
