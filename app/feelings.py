"""Words for sadness, stress and loneliness, and for wanting to share something personal.

Brought over from the VeriSahay Basic project. Must not import FastAPI. Self-harm and every danger
sign are always checked first, see app/core.py. All texts must be cleaned.
"""

from typing import Literal

from app.people import who_needs_help
from app.text import words

_LONELY = r"(?:feel\S*|fil|mehsoo?s|mahsoo?s|lagta|lagti|lag <raha>)"

_FEELING = words(
    r"depres\S*|dipres\S*|sad|sadness|unhappy|miserable|hopeless\S*|helpless|worthless|lonely|loneliness",
    r"(?:feel\S*|so|all|completely|always|very)~1 alone|anxi(?:ous|ety)\S*|panic\S*|stress(?:ed|ful|ing)?",
    # Shame after a loss
    r"(?:cant|cannot|can not|how (?:can|will|do) i)~1 face~2 (?:family|parents|wife|husband|children|anyone|everyone|people|them)",
    r"(?:kya|kaise|क्या|कैसे) (?:muu?n?h|मुंह) (?:dikha|दिखा)\S*|(?:muu?n?h|मुंह) (?:dikhane|दिखाने) (?:layak|laayak|लायक)",
    r"overwhelmed|nervous\S*|heart ?broken|cry|cries|crying|cried|mental\S*|emotional\S*|burn(?:t|ed)? ?out",
    r"feel\S* (?:so |very )?empty",
    r"(?:feel\S*|been|is|am|im)~1 (?:low|down)(?= (?:since|after|lately|these|for|and|because|all|today) | $)",
    r"feel\S* (?:(?:so|very|really|just|like|a|an|such|completely|totally|quite|bit|always|too) )*"
    r"(?:failure|loser|useless|hollow|low|down|lost|broken|drained|heavy|guilty|ashamed|unloved|unwanted|homesick)",
    r"life feels~2 heavy|(?:numb|dead|empty|hollow|broken|hurting) inside|homesick|heavy heart",
    r"heart (?:is|feels) (?:so |very )?heavy|grief|griev\S+|frustrat\S+|break ?down|no ?(?:one|body) to talk",
    r"(?:very|so|too) tense|dimag~1 tense|(?:very|so|bahut|bohot|bilkul|ekdum) akel[aei]",
    r"andar se (?:toot|tut|khaa?li)\S*|(?:sab|kuch|sab kuch|kuch bhi) (?:bekaa?r|ac+h+a <no>|feeka)",
    r"(?:awful|terrible|horrible|bad|low) about (?:myself|my life)|(?:cant|cannot) stop (?:worry|think|cry|overthink)\S*",
    r"overthink\S*|ro(?:ti|ta) (?:hoon|hun|hu|hai|hain)|nothing (?:makes|feels)~4 (?:happy|good)",
    r"(?:not|never|dont|cant)~2 happy|lost (?:all )?(?:interest|hope)|no (?:hope|motivation)",
    r"hate (?:myself|my life)|(?:nobody|no one) (?:loves|cares|understands|likes)|mood~1 (?:off|kharab|low|swings?)",
    # By meaning: out of place, close to tears, not oneself, no trust in oneself
    r"(?:feel\S*|felt)~3 (?:like )?(?:a |an )?(?:stranger|outsider|nobody|burnt out|left out|invisible)|dont (?:belong|fit in)",
    r"tear(?:s|ing)? up|in tears|teary|(?:not|hasnt|havent)~2 (?:been )?(?:himself|herself|myself|themselves)",
    r"(?:barely|hardly|stopped|doesnt|not)~1 (?:talk|talks|talking|speak|speaks|eat|eats|eating|smile|smiles)(?: to (?:us|anyone|me))?(?= $)",
    r"(?:khud|apne) (?:par|pe)~1 bharosa~2 <no>|(?:bahut|bohot|bada) (?:bura|ajeeb) (?:lag|feel|mehsoo?s)\S*",
    r"(?:dil|jee|mann?)~1 <no> lag\S*|(?:bilkul|poori tarah|puri tarah) (?:toot|tut)\S*|(?:bilkul|पूरी तरह|बिल्कुल) टूट\S*",
    r"(?:rishta|shaa?di|sagai) (?:toot|tut)\S*|(?:दिल|जी)~1 नहीं लग\S*|(?:बहुत) (?:बुरा|अजीब) (?:लग|महसूस)\S*",
    r"अकेल[ाेी]~1 (?:पा|समझ)\S*|खुद (?:पर|पे)~1 भरोसा~2 नहीं|(?:रिश्ता|शादी|सगाई) टूट\S*",
    r"(?:not|never) good enough|good for nothing|(?:looks?|seems?|sounds?|been)~2 (?:low|down|sad|upset|withdrawn)",
    r"(?:not|hasnt|havent|wont|doesnt)~1 (?:come|coming|leave|leaving|left)~2 (?:his|her|my|their) room",
    r"break ?up~2 (?:hua|ho|hui|ke baad)|ब्रेकअप",
    r"worr(?:y|ied|ying)|(?:cant|cannot|dont) sleep(?= (?:at|because|due|and|from|properly) |(?= $))|(?:very|so|really|always)~1 anxious",
    r"(?:lonely|sad|stressed|useless|worthless|hopeless|empty|numb|miserable)",
    r"yaad~2 (?:aati|aa rahi|satati)|(?:dimaa?g|mood) (?:kharab|off|bhaari)|bahut pareshan|gumsum|chup~1 (?:rehta|rehti|rehte)",
    r"(?:याद)~2 (?:आती|आ रही|सताती)|(?:दिमाग|मूड) खराब|बहुत परेशान|गुमसुम|चुप~1 (?:रहता|रहती|रहते)",
    r"(?:kisi|kisee|किसी)~1 (?:laa?yak|kaa?m|लायक|काम)~2 <no>|(?:mann?|मन)~2 <no> lag\S*|मन~2 नहीं लग\S*",
    # Hinglish
    r"tension|tanaa?v|udaa?s\S*|dukhi|niraa?sh?\S*|hataa?sh|maa?yoo?s|akel[ae]pan",
    rf"akel[aei]~4 {_LONELY}|{_LONELY}~4 akel[aei]|man+~4 <no> (?:lag|kar)\S*",
    r"(?:man+|dil)~1 (?:bhaa?ri|udaa?s|dukhi)|ghab[r]+a\S*|bechain\S*|ron[ae] (?:aa|ka)\S*",
    rf"ro(?:ti|ta|te) (?:reh|rah|hoon|hu)\S*|ro rah[aei]|(?:toot|tut|tuut)\S*(?: hu[ai])? {_LONELY}",
    r"(?:dil|himmat) (?:toot|tut)\S*|ma+nsik",
    # Hindi
    r"डिप्रेश\S*|अवसाद|उदास\S*|दुखी|निराश\S*|हताश|मायूस\S*|अकेल[ाे]पन|अकेल[ाेी]~4 (?:महसूस|लग)\S*|बहुत अकेल\S*",
    r"अंदर से (?:टूट|खाली)\S*|(?:सब|कुछ|सब कुछ|कुछ भी) (?:बेकार|अच्छा नहीं)|मूड~1 (?:खराब|ऑफ)",
    r"रो(?:ती|ता) (?:हूं|है|हैं)|बेचैन\S*|घबरा\S*|चिंता|तनाव|टेंशन|स्ट्रेस|एं[गज]\S*टी|पैनिक|रोना आ\S*",
    r"रो(?:ती|ता|ते) रह\S*|रो रह\S+|मन~4 नहीं (?:लग|कर)\S*|मन~1 (?:भारी|दुखी)|दिल टूट\S*|मानसिक",
)
# Something is happening that needs its own help. The feeling must not hide it.
_CONCRETE = words(
    r"(?:battery|signal|volume|network|internet|balance|charge|price|fuel|petrol)~2 (?:is |was )?(?:low|down|dead)",
    # the body: "she has hives and can barely talk" is not sadness
    r"hives|rash(?:es)?|allerg\S*|swell\S*|swollen|blood|bleed\S*|fever|injur\S*|wound\S*|khoon|khun|bukhaa?r|sooj\S*|khujli|zakhm\S*",
    r"एलर्जी|सूज\S*|खून|बुखार|खुजली|जख्म\S*|दाने",
    r"missing|(?:cant|cannot) find|lost my~1 (?:son|daughter|child|kid|baby|phone|wallet|bag)|stole\S*|theft",
    r"robb\S+|stalk\S*|follow(?:s|ing|ed) (?:me|her|him|us)|blackmail\S*|harass\S*|molest\S*|rape\S*",
    r"touch(?:es|ed|ing) me|trapped|locked|baby|infant|newborn|toddler|viral|navjaat|darwa[zj]a tod\S*",
    r"(?:car|bike|scooter|scooty|auto|truck|bus|gaa?di)|takra\S*|कार|बाइक|स्कूटर|गाड़ी|बस (?:से|में|ने|का|के|की)|ट्रक|टकरा\S*",
    r"(?:child|kid|bac+h+\S*)~4 (?:cry\S*|ro rah\S+)|kho ga\S+|gum ho\S*|chori|chura\S*|peecha|pichha|ched\S*",
    r"खो ग\S+|गुम|चोरी|पीछा|ब्लैकमेल|छेड़\S*|वायरल|नवजात|शिशु",
)
# "Mental illness" and "emotional pain" are feelings, not a body problem.
_OF_THE_MIND = words(r"(?:mental\S*|emotional\S*|ma+nsik) \S+|मानसिक \S+|burn(?:t|ed)? ?out")
# Here it is enough that it is another person. For injuries, app/people.py stays more careful.
_PEOPLE = words(
    r"(?:colleague|classmate|boyfriend|girlfriend|partner|neighbou?r|teacher|boss|student|flatmate|gf|bf)",
    r"padosan|sahkarmi|सहकर्मी|पड़ोसन|टीचर",
)
# "I don't want to talk to anyone": not a person who needs help.
_NOBODY = words(
    r"(?:uski|unki|iski|kisi ki|उसकी|उनकी|किसी की)~2 (?:yaad|याद)|(?:kisi|किसी)~1 (?:laa?yak|kaa?m|लायक|काम)",
    r"kisi (?:se|kaam|cheez|bhi)|किसी (?:से|काम|चीज|भी)|(?:talk|speak) to (?:some|any)(?:one|body)",
    r"tell some(?:one|body)|like an? (?:complete |total )?stranger",
)
_PERSONAL = (
    r"(?:story|breakup|break up|secret|heart|feelings?|problems?|past|pain|personal|private|relationship"
    r"|love life|mind|kahani|raaz|dil ki|man+ ki|baat\S*|niji)"
)
_WANTS_TO_SHARE = words(
    rf"(?:share|tell you|talk about|talk to you about|open up|vent|confess)~4 {_PERSONAL}",
    r"(?:share|tell you) something|(?:want|need|like|can|could|may)~3 (?:talk|vent|open up)(?= (?:(?:to|with) (?:you|someone|somebody) |$))",
    r"(?:need|want) someone to (?:talk to|listen)|will you listen|can you listen",
    rf"{_PERSONAL}~4 (?:share|batan[aei]|bata (?:sak\S+|du|dun|doon)|kehn[aei]|keh sak\S+|sunan[aei])",
    r"(?:kisi|aap|aapse|tum|tumse)(?: se)?~2 baat kar(?:ni|na|sak\S*| sak\S*)|kuch (?:share|batana|kehna)",
    r"(?:कहानी|राज|दिल की|मन की|निजी|पर्सनल|ब्रेकअप|कुछ|बात\S*)~4 (?:शेयर|बताना|बताऊं|बता सक\S+|कहना|कह सक\S+|सुनाना)",
    r"(?:किसी|आप)(?: से|से)~2 बात कर(?:नी|ना| सक\S*)",
)


def without_mind_words(text: str) -> str:
    return _OF_THE_MIND.sub(" ", text)


def feeling(text: str) -> Literal["self", "other"] | None:
    """Who has the feeling, or None. If it is not clear, the reply speaks to the user."""
    if not _FEELING.search(text) or _CONCRETE.search(text):
        return None
    who = who_needs_help(
        _PEOPLE.sub(" friend", _NOBODY.sub(" ", text)), [("feeling", _FEELING)]
    )
    return "other" if who == "other" else "self"


def wants_to_share(text: str) -> bool:
    return bool(_WANTS_TO_SHARE.search(text)) and not _CONCRETE.search(text)
