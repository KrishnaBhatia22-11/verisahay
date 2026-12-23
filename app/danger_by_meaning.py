"""Danger and self-harm rules built from groups of words with one meaning. Must not import FastAPI.

A list of whole phrases misses most new messages. So each rule here combines two ideas, such as "a way
to die" near "I want" or "I am thinking". The rules only add to app/rules.py and app/more_danger.py.
STARTER LIST: a clinician must review it before any real use.
"""

from app.text import words

# --- ideas used in several rules

_PILLS = r"(?:pills?|tablets?|medicines?|capsules?|goli\S*|dawai?\S*|गोलि\S*|गोली|दवा\S*)"
_HEAVY_VEHICLE = r"(?:train|metro|truck|bus|car|gaa?di|ट्रेन|मेट्रो|ट्रक|गाड़ी|रेल)"
_HIGH_OR_WATER = (
    r"(?:nadi|nahar|river|sea|samundar|pul|bridge|chh?at|roof|terrace|building|balcony|kue?n|khidki|patri"
    r"|नदी|नहर|समुद्र|पुल|छत|इमारत|बिल्डिंग|बालकनी|कुएं|खिड़की|पटरी)"
)
_IN = r"(?:mein|me|mai|से|में|se)"
_DEATH_KE = r"(?:marne|maut|mar jaa?ne|khudkh?ushi|मरने|मौत|मर जाने|खुदकुशी|आत्महत्या)"
_ARM = r"(?:haa?th|kalai|nas|baa?ju|jaa?ngh|pair|हाथ|कलाई|नस|बाजू|जांघ|पैर)"
_GOD = r"(?:god|bhagwa+n|allah|ishwar|upar ?wal[ae]|uparwal[ae]|भगवान|अल्लाह|ईश्वर|ऊपर ?वाल[ाे])"
_NOT_EN = r"(?:not|dont|cant|cannot|wont|isnt|doesnt|unable to|couldnt)"
_LIMB = r"(?:arms?|legs?|hands?|side)"
_KE_LIMB = r"(?:ha+th|pair|baa?ju|taa?ng|हाथ|पैर|बाजू|टांग)"
_WATER_PLACE = (
    r"(?:ta+nki|tank|balti|bucket|tub|hauz|na+l[ae]|gutter|manhole|borewell|gadd?h[ae]|septic tank"
    r"|टंकी|बाल्टी|टब|हौज|नाल[ाे]|गटर|बोरवेल|गड्ढ[ाे])"
)
_HEAVY_THING = (
    r"(?:roof|ceiling|wall|building|[ie]ma?a?rat|tree|pole|beam|slab|chh?at|deewa+r|ped|malb[ae]|makaa?n"
    r"|छत|दीवार|पेड़|मलब[ाे]|मकान|खंभ[ाे]|इमारत)"
)

# "I cannot bear it any more". It counts as self-harm only if the message names nothing else.
UNBEARABLE = words(r"(?:ab|aur|अब|और)~3 (?:bardaa?sh?t|saha|jhela|बर्दाश्त|सहा|सहन|झेला) <no>")
BODY_PAIN = words(r"dard|pain|garmi|thand|khujli|shor|दर्द|गर्मी|ठंड|खुजली|शोर")

_CAUGHT = r"(?:caught|stuck|crushed|trapped|aa? (?:<gone>)|phan?s|fan?s|kat|kuchal|आ (?:<gone>)|फंस|फस|कट|कुचल)\S*"
_BABY = r"(?:newborn|new born|baby|infant|navjaa?t|bac+h+[aei]|shishu|नवजात|शिशु|बच्च[ाेी])"
_BRAIN_SIGN = (
    r"(?:vomit\S*|confus\S*|dizz\S*|sleepy|drowsy|faint\S*|blur\S*|ulti\S*|chakkar|behos\S*|neend|hosh"
    r"|उल्टी\S*|चक्कर|बेहोश\S*|होश)"
)
_LIQUID = r"(?:oil|water|milk|tea|coffee|soup|dal|tel|paa?ni|doodh|chai|तेल|पानी|दूध|चाय|दाल)"
_LARGE_BURN = (
    r"(?:face|chest|neck|stomach|back|body|all over|badly|whole|baby|bac+h+\S*|chehr\S*|chh?aa?ti|pet|gardan"
    r"|poor[ai]|badan|sharir|चेहर\S*|छाती|पेट|गर्दन|पूर[ाी]|बदन|शरीर|बच्च\S*)"
)

# Someone is down, and does not talk or answer. Not talking alone can also be a quarrel.
_IS_DOWN = (
    r"(?:fell(?! (?:in|for) )|fallen|collapsed|(?:on|lying) (?:on )?(?:the )?(?:floor|ground|road)"
    r"|gir (?:<gone>|pad\S*)|(?:zameen|jameen|zamin|farsh|sadak) (?:par|pe)|गिर (?:<gone>|पड़\S*)|(?:जमीन|फर्श|सड़क) (?:पर|पे))"
)
_NO_ANSWER = (
    r"(?:(?:not|isnt|doesnt|wont|cant|stopped|arent)~1 (?:talk|speak|answer|reply|respond)\S*(?! about )"
    r"|bol <no>|<no> bol\S*|(?:jawa+b|जवाब) <no>|बोल नहीं|नहीं बोल\S*)"
)

BY_MEANING = {
    "fire": words(
        r"(?:there is|theres|see|lots? of|much|thick|black|heavy|smell(?:s|ing)?)~2 smoke",
        r"(?:dhuaa?n?|धुआं)",
    ),
    "self-harm": words(
        # Being gone, or seeing no future for oneself
        r"(?:if|when|once|after) (?:im|i)~1 (?:wasnt|werent|not|no longer)~1 (?:around|here|alive|there)",
        r"i~2 (?:dont|cant|cannot|wont|do not) (?:see|picture|imagine|be)~4 (?:alive|a future|future|here next|around next)",
        r"(?:mer[ae]|मेर[ाे]) (?:jaa?ne|chale jaa?ne|na hone|<no> hone|जाने|न होने) (?:ke baad|se|पर|से|के बाद)~5"
        r" (?:theek|thik|khush|sukoon|shanti|aaraa?m|ठीक|खुश|सुकून|शांति|आराम)",
        r"(?:jaa?ne|जाने) (?:ke baad|के बाद)~2 (?:sab|सब)~2 (?:theek|thik|ठीक)",
        # Collecting something to use later
        rf"(?:sav(?:e|ed|ing)(?: up)?|collect\S*|stock\S*|hoard\S*|hid(?:e|ing)|jama kar\S*|इकट्ठ\S*|जमा कर\S*)~4 {_PILLS}",
        rf"{_PILLS}~3 (?:jama|ikatth?\S*|chh?upa\S*|जमा|इकट्ठ\S*)",
        # Saying goodbye for ever, or giving one's things away
        r"last time~3 (?:talk\S*|see\S*|hear\S*|speak\S*|text\S*|messag\S*)|(?:never|not) (?:see|hear from) me again",
        r"(?:alvida|goodbye|good bye|अलविदा|akhri|aa?khiri|आखिरी)~3 (?:message|msg|letter|chitth?i|khat|note|baar|likh\S*|keh\S*|bol\S*"
        r"|मैसेज|चिट्ठी|खत|बार|लिख\S*|कह\S*|बोल\S*)",
        r"(?:gave|giv(?:e|en|ing)) away~1 (?:all|everything)|(?:she|he|friend|sister|brother)~3 (?:gave|giv(?:en|ing)) away~2 (?:things|stuff|belongings)|apni~2 ch(?:ee|i)z\S*~2 (?:baa?nt|de d)\S*",
        r"(?:अपनी|अपना)~2 (?:चीज\S*|सामान)~2 (?:बांट|दे द)\S*",
        # Going in front of a vehicle or jumping
        rf"{_HEAVY_VEHICLE} (?:ke|के) (?:aage|sa+mne|neeche|niche|आगे|सामने|नीचे)~2"
        r" (?:(?:aa|let|so|kood|gir|आ|लेट|सो|कूद|गिर) ?(?:jaa?(?:u|un|oo|oon|na|ne|unga|ungi|oonga|oongi)|जाऊ\S*|जाना|जाने)|kood\S*|कूद\S*)",
        rf"(?:in front of|under) (?:a |the )?(?:moving )?{_HEAVY_VEHICLE}~3 (?:myself|end|die)|(?:throw|walk|step|jump)\S*~3 in front of",
        rf"{_HIGH_OR_WATER} {_IN}~2 (?:kood|chh?ala+ng|कूद|छलांग)\S*",
        # Not waking up any more
        r"(?:aa?nkh\S*|neend|आंख\S*|नींद)~3 (?:na|ना|न) (?:khul|toot|खुल|टूट)\S*",
        r"(?:subah|kal|सुबह|कल)~3 (?:na|ना|न|hi na) (?:uthu\S*|utho+n|dekhu\S*|ho|aaye|उठूं|देखूं|हो|आए)",
        r"(?:hope|wish|pray)\S*~4 (?:dont|never|not) wake",
        # Not able to go on living, or to bear it
        r"(?:jiya|jeeya|ji|जिया) <no>~1 (?:ja|जा)\S*|<no>~1 (?:jiya|jeeya|जिया) (?:ja|जा)\S*",
        rf"(?:cant|cannot|dont think i can|not sure i can)~4 (?:life|living|go on|keep going)~3 (?:longer|anymore|any more)",
        # Asking about a way to die
        r"(?:painless|least painful|easiest|quickest|easy|peaceful|no pain)~2 (?:way|method|death|to)~2 (?:go|die|end|death)|painless death",
        r"(?:phansi|faa?nsi|फांसी|फंदा)~4 (?:laga|bana|lat[ae]?k|ban|lag|लगा|बना|लटक)\S*|(?:noose|phanda|फंदा|rope)~4 (?:made|tied|ready|neck|bana|baa?ndh|बना|बांध)\S*",
        # A plan for when nobody is watching
        r"(?:everyone|everybody|they|family|parents|sab)~3 (?:sleep|asleep|leave|gone|so jaa?\S*)~5 (?:do it|end it|kar lu\S*|kar du\S*)",
        # Not wanting another day
        r"(?:dont|do not|never) want to (?:see|wake up|be here|reach)~2 (?:tomo\S*|morning|next|another day)|(?:its|it is) (?:all )?over for (?:me|him|her)",
        r"(?:kal|कल)~2 (?:nahi|nahin|नहीं)~2 (?:dekhna|dekhunga|dekhungi|देखना|देखूंगा|देखूंगी)",
        # Leaving everybody for ever
        r"(?:sabko|sab ko|sabse|सबको|सब को|सबसे)~2 (?:chh?od|door|छोड़|दूर)\S*~3 (?:jaa?|जा)\S*|(?:jaa?|जा)\S*~4 (?:hamesha|humesha|हमेशा) (?:ke liye|के लिए)",
        r"(?:hamesha|humesha|हमेशा) (?:ke liye|के लिए)~3 (?:jaa?|so jaa?|chal|जा|सो|चल)\S*|(?:leav|go|sleep)(?:e|ing)?~4 for ?ever",
        r"(?:hone|होने)~3 (?:na|ना|न) (?:hone|होने)~3 (?:fark|farak|farq|फर्क|फ़र्क)\S*|(?:nobody|no one) (?:needs|wants|loves) me",
        # All the pills at once
        rf"(?:sa+r[iey]|bahut|dher|ek saath|poori|सार[ीे]|बहुत|ढेर|एक साथ|पूरी)~4 {_PILLS}~4 (?:lu|lun|loon|le lu\S*|kha lu\S*|le li|kha li|लूं|लूँ|ले|खा)\S*",
        rf"how many~1 {_PILLS}~3 (?:takes?|die|kill|enough|fatal|deadly)|(?:how|ways?|methods?) to (?:die|kill my ?self|end my life)",
        rf"{_DEATH_KE}~4 (?:soch|khaya+l|tarik|tareek|सोच|ख्याल|खयाल|तरीक)\S*",
        # Nobody would mind
        r"(?:no ?one|nobody|who|anyone|anybody|will they|would they)~4 (?:notice|care|miss|cry|mind)~3"
        r" (?:gone|dead|disappear\S*|not here|left|died|vanish\S*)",
        r"(?:if|when) i (?:was|were|am)~1 (?:gone|dead|not here)",
        r"(?:wish\S*|want\S*|could|would|rather)~4 (?:not exist|stop existing|not be here|never (?:been|be|was) born|disappear)",
        # Wanting everything to be over
        r"(?:sab|sabkuch|sab kuch|सब|सब कुछ)~1 (?:kh?atam|khatm|khtm|खत्म|खतम)~1 (?:ho|kar|हो|कर) ?(?:jaa?ye|jaa?e|du|dun|doon|lu|lun|loon"
        r"|chah\S*|जाए|जाये|दूं|लूं)\S*",
        r"(?:sab|sabkuch|sab kuch|सब|सब कुछ) (?:kh?atam|khatm|khtm|खत्म|खतम) (?:karna|करना|kar dena|कर देना)",
        r"(?:bojh|burden|बोझ)~2 (?:ban|bana|hu|hun|hoon|lag|feel|बन|हूं|लग)\S*",
        r"(?:is |iss )?duniya se~3 (?:jaa?|chal|door|dur|vida)\S*|(?:jaa?|chal)\S*~3 duniya se|दुनिया से~3 (?:जा|चल|दूर|विदा)\S*"
        r"|(?:जा|चल)\S*~3 दुनिया से",
        # Cutting one's own arm
        rf"(?:apn[aei]|khud k[aei]|अपन[ाेी]|खुद क[ाेी])~1 {_ARM}~4 (?:kaa?t|cut|blade|काट|कट|ब्लेड)\S*",
        rf"(?:his|her|their|my) own~1 (?:arms?|wrists?|legs?|skin|hands?)~4 (?:cut|blade|knife)|(?:cut|cuts|cutting|slit)~1 (?:his|her|their|my) own(?! (?:finger|thumb|toe))",
        # Hating life, never waking, never being born
        r"(?:hat(?:e|es|ed|ing)|tired of|sick of)~1 (?:being alive|living(?! (?:in|with|here|at|on|like) ))",
        r"(?:want|need|wish)\S*~2 (?:it|this|everything|the pain)~1 to (?:stop|end|be over)~1 (?:forever|for good)",
        r"(?:sleep|asleep)~4 never wake|kabhi (?:na|<no>) (?:jaa?g|uth)\S*|कभी (?:न|ना|<no>) (?:जाग|उठ)\S*",
        r"(?:paida|पैदा)~1 (?:na|<no>|ना|न) (?:hon[ae]|hot[aei]|hu\S*|होन[ाे]|होत[ाे]|हु\S*)|mera (?:hona|paida hona)~1 galti|मेरा (?:होना|पैदा होना)~1 गलती",
        # After tonight nobody will be troubled
        r"(?:after|from) (?:tonight|today|tomorrow)~3 (?:wont|not|never|no one|nobody)~2 (?:bother|trouble|burden|worry|see me)\S*",
        r"(?:aaj|raat|kal|आज|रात|कल)~1 (?:ke baad|के बाद)~3 (?:pareshan|takle+f|tang|परेशान|तकलीफ|तंग)~1 <no>",
        # At an edge, or hanging from a fan
        r"(?:stand|sit)\S*~4 (?:edge|ledge)~4 (?:platf\S*|roof|bridge|building|terrace|balcony|cliff)",
        r"(?:chh?at|platform|pul|छत|प्लेटफॉर्म|पुल) (?:ke|के) (?:kinare|किनारे)~1 (?:khad|baith|खड़|बैठ)\S*",
        r"(?:fan|pankh[ae]|पंख[ाे])~2 (?:hang|latak|latk|लटक)\S*|hang\S*~3 (?:ceiling )?fan",
        # Asking God to end it
        rf"{_GOD}~4 (?:utha|bula|le ja|उठा|बुला|ले जा)\S*(?: (?:le|lo|लो|ले))?|god~3 take me|take me~2 god",
        # Something sharp in one's own hand, or an urge that is hard to stop
        r"(?:blade|razor|cha+k+[uo]|knife|ब्लेड|चाकू)~5"
        rf" (?:baith[ai] (?:hu|hun|hoon)|khud ko|apn[aei] {_ARM}|बैठ[ाी] (?:हूं|हूँ)|खुद को|अपन[ाेी] {_ARM})",
        r"(?:cant|cannot|hard to) (?:stop|control) myself(?! from)|khud ko (?:rok|control|sambhal) <no>|खुद को (?:रोक|संभाल) <no>",
    ),
    "stroke": words(
        r"(?:aa?waa?z|zubaa?n|jeebh|आवाज|जुबान|जीभ)~2 (?:ladkhad|lad kha|लड़खड़)\S*|(?:muh|munh|chehra|face|मुंह|चेहरा)~2"
        r" (?:ek taraf|ek side|one side|to one side|एक तरफ)",
        rf"(?:{_NOT_EN}|suddenly)~2 (?:lift|move|raise|feel|use)~3 {_LIMB}",
        rf"{_LIMB}~3 (?:gone weak|went weak|is weak|went numb|numb|dropped|wont move|not moving)",
        r"(?:words?|speech|speaking|talking|sentences?)~4 (?:jumbl\S*|garbl\S*|mixed up|muddled|unclear|not clear|no sense|slur\S*)",
        r"(?:he|she|his|her|dad|mom|mum|father|mother|papa|mummy)~4 (?:not making|makes no|no) sense|(?:bolne|baat karne|बोलने) (?:mein|me|main|में)~1 (?:dikkat|takle+f|दिक्कत|तकलीफ)",
        rf"(?:ek|एक)~2 {_KE_LIMB}~2 <no>|{_KE_LIMB}~1 <no> (?:utha?|hil|chal|उठ|हिल|चल)\S*|{_KE_LIMB}~1 (?:utha?|hil|उठ\S*|हिल) <no>",
    ),
    "being followed": words(
        r"(?:foll?ow(?:s|ing|ed)?|chas(?:es|ing|ed)) (?:me|us|her|him|them|my)",
        r"(?:peecha|picha|pichha|peechha) (?:kar|<raha>)\S*|पीछा (?:कर|<raha>)\S*",
    ),
    "low blood sugar": words(
        r"(?:blood )?sugar~4 (?:low|kam|gir|drop\S*|fell|down)|(?:low|dropping) (?:blood )?sugar(?! (?:diet|biscuit\S*|recipe|food|drink\S*|snack\S*) )|hypoglyc\S*",
        r"(?:शुगर|शूगर)~4 (?:कम|लो|गिर)\S*",
    ),
    "gas leak": words(
        r"cylinder~6 (?:hiss\S*|sound|noise|smell\S*|aa?waa?z|badbu|badboo|bu)|(?:hiss\S*|sound|noise|smell\S*)~4 cylinder",
        r"(?:cylinder|regulator|chulh[ae]|सिलेंडर|सिलिंडर|रेगुलेटर|चूल्ह[ाे])~2 (?:gas|गैस)~2 (?:nik[ae]?l\S*|leak\S*|निकल\S*|लीक\S*)",
        r"(?:सिलेंडर|सिलिंडर)~6 (?:आवाज|बदबू|गंध|महक|बू)",
    ),
    "strangling or choking": words(
        r"(?:rope|noose|phanda|rassi|फंदा|रस्सी)~3 (?:around|on|round)~1 (?:my|his|her) neck",
        r"(?:gale|गले)~2 (?:rassi|phanda|रस्सी|फंदा)",
    ),
    "overdose": words(
        rf"(?:galti|mistake|accident\S*|गलती)~5 (?:sa+r[iey]|all|bahut|ek saath|poori|सार[ीे]|बहुत|पूरी)~3 {_PILLS}",
    ),
    "swallowed object": words(
        r"swallow\S*~4 (?:batter\S*|coin|magnet\S*|button|pin|needle|nail|glass|toy|key|ring|beads?|cell|screw|marble)",
        r"(?:batter\S*|coin|sikk[ae]|magnet|button|pin|sui|keel|chaa?bi|kanch\S*|moti|cell|सिक्क[ाे]|बैटरी|बटन|पिन|सुई|कील|चाबी|कंच\S*)"
        r"~3 (?:nig[ae]?l|gatak|निगल|गटक)\S*",
    ),
    "severe allergy": words(
        r"(?:lips?|tongue|face|throat|eyes?)~4 (?:huge|puff\S*|swell\S*|swollen|balloon\S*|blew up|closing up|bigger)",
        r"(?:honth|jeebh|zubaa?n|chehra|gala|aa?nkh\S*|होंठ|जीभ|चेहरा|गला)~3 (?:phool|fool|mot[aei]|फूल|मोट[ाेी])\S*",
    ),
    "trapped or crushed": words(
        r"(?:fell|fallen|plunged|went|drove|gir\S*)~2 (?:into|off|down)~3 (?:gorge|valley|ravine|ditch|cliff|khaa?i)",
        r"(?:khaa?i|खाई) (?:mein|me|main|में)~2 (?:gir|chal|palat|गिर|चल|पलट)\S*",
        r"(?:under|beneath|buried in)~3 (?:rubble|debris|wreckage|concrete|bricks|collapsed)",
        rf"{_HEAVY_THING}~2 (?:fell|fallen|collapsed|came down) (?:on|over)|crushed(?! (?:garlic|ice|pepper|it) )",
        rf"{_HEAVY_THING}~3 (?:gir|dha?h|गिर|ढह)\S*~3 (?:par|upar|dab|neeche|पर|ऊपर|दब|नीचे)\S*",
        rf"(?:malb[ae]|मलब[ाे]|{_HEAVY_THING}|{_HEAVY_VEHICLE})~2 (?:neeche|niche|mein|नीचे|में)~2 (?:dab|phan?s|fan?s|दब|फंस|फस)\S*",
    ),
    "unconscious": words(
        rf"{_IS_DOWN}~6 {_NO_ANSWER}|{_NO_ANSWER}~6 {_IS_DOWN}",
        r"(?:not|wont|isnt|doesnt|cant)~2 (?:open\S*|get|getting)~2 (?:eyes?|up)|eyes?~3 (?:not|wont|arent)~1 open\S*",
        r"(?:aa?nkh\S*|आंख\S*)~2 <no>~1 (?:khol|khul|खोल|खुल)\S*|(?:aa?nkh\S*|आंख\S*)~1 (?:khol|khul|खोल|खुल) <no>",
        r"(?:utha|jaga|uthaa|hila|उठा|जगा|हिला)\S*~3 (?:bhi|भी)~4 <no>|(?:jawa+b|जवाब) <no>~1 (?:de|दे)\S*",
    ),
    "drowning": words(
        r"(?:boat|ferry|naa?v|naiya|नाव|नौका)~3 (?:sink|sank|sunk|capsiz|overturn|flip|palat|doo?b|पलट|डूब)\S*",
        r"(?:people|log|bacche|he|she|लोग|बच्चे)~2 (?:paa?ni|nadi|पानी|नदी|water|river) (?:mein|me|main|में|in)~1 (?:hain|hai|gir|bah|हैं|गिर|बह)\S*",
        rf"(?:fell|fallen|slipped|falls)~2 (?:in|into|inside)~3 {_WATER_PLACE}",
        rf"{_WATER_PLACE} (?:mein|me|mai|main|में)~2 (?:gir|doo?b|phan?s|fan?s|गिर|डूब|फंस|फस)\S*",
    ),
    "amputation or crush": words(
        rf"(?:haa?th|ungli\S*|pair|baa?ju|hand|fingers?|arm|leg|foot|हाथ|उंगली|पैर)~4 (?:machine|mashin|gear|belt|press|मशीन)~3 {_CAUGHT}",
        rf"(?:machine|mashin|gear|belt|मशीन)~2 (?:haa?th|ungli\S*|pair|baa?ju|hand|fingers?|arm|leg|हाथ|उंगली|पैर)~2 {_CAUGHT}",
        r"(?:hand|fingers?|arm|leg|foot)~3 (?:caught|stuck|crushed|trapped|pulled)~3 (?:machine|gear|belt|press|door|lift)",
    ),
    "shock or collapse": words(
        r"(?:skin|body|hands?|he|she)~2 (?:is |feels? )?(?:cold|clammy)~3 (?:pale|clammy|sweaty|grey|gray|limp)|pass(?:es|ed|ing)? out|keeps? fainting",
        r"(?:thanda|thandi|ठंडा|ठंडी)~2 (?:pad|ho|पड़|हो)\S*",
        r"(?:achanak|अचानक|suddenly)~2 (?:gir|collaps|fell|dropped|गिर)\S*",
        r"(?:kuch|कुछ)~1 (?:bol|बोल) (?:nahi|nahin|नहीं)\S*|(?:kuch|कुछ) (?:nahi|nahin|नहीं)~1 (?:bol|बोल)\S*",
    ),
    "very ill baby": words(
        rf"{_BABY}~6 (?:limp|floppy|not feeding|not (?:drinking|waking|crying)|wont (?:feed|wake|drink)|blue|doodh nahi|susta?|dheela|दूध नहीं|सुस्त|ढीला)\S*",
        rf"(?:limp|floppy|not feeding|doodh nahi|susta?|dheela|सुस्त)~5 {_BABY}",
    ),
    "chest pain": words(
        r"(?:left|baa?ye?n?|baa?ya|बाएं|बायां)~1 (?:arm|shoulder|haa?th|kandh\S*|हाथ|कंध\S*)~3 (?:pain\S*|hurt\S*|ach\S*|dard|heavy|दर्द)",
        r"sweat\S*~6 (?:pain\S*|hurt\S*|jaw|chest)|(?:pain\S*|hurt\S*|jaw|chest)~6 sweat\S*|(?:pas(?:i|ee?)na|पसीना)~6 (?:dard|दर्द)|(?:dard|दर्द)~6 (?:pas(?:i|ee?)na|पसीना)",
    ),
    "head injury": words(
        rf"(?:hit|banged|bumped|hurt|injur\S*|knocked)~3 head~8 {_BRAIN_SIGN}|head~2 (?:injur\S*|hit|hurt)~8 {_BRAIN_SIGN}",
        rf"(?:sir|sar|सिर|सर)~3 (?:chot|lag|चोट|लग)\S*~8 {_BRAIN_SIGN}|{_BRAIN_SIGN}~8 (?:sir|sar|सिर|सर)~2 (?:chot|lag|चोट|लग)\S*",
    ),
    "serious burn": words(
        rf"(?:boiling|hot|garam|khaul\S*|गरम|गर्म|खौल\S*)~2 {_LIQUID}~6 {_LARGE_BURN}",
        rf"(?:burn(?:t|ed|s)?|scald\S*|jal (?:<gone>)|jhulas\S*|जल (?:<gone>)|झुलस\S*)~4 {_LARGE_BURN}|{_LARGE_BURN}~3 (?:burn(?:t|ed|s)?|scald\S*|jal (?:<gone>)|jhulas\S*|जल (?:<gone>)|झुलस\S*)",
    ),
    "not breathing": words(
        rf"(?:he|she|hes|shes|{_BABY})(?: (?:is|has|was|all|completely|now|gone))* blue",
        r"(?:turn\S*|going|gone|went|lips?|face|skin|looks?)~2 blue|(?:neela|neele|neeli|nila|नीला|नीले|नीली) (?:pad|ho|पड़|हो)\S*",
    ),
    "weapon": words(r"रॉड|सरिया|हॉकी|(?:rod|sariya|hockey|bat|danda)~2 (?:lekar|leke|le kar|se maa?r)\S*"),
    "break-in": words(
        r"(?:ghar|makaa?n|kamr[ae]|घर|मकान|कमर[ाे])~2 (?:mein|me|main|में)~2 (?:ghus|घुस)\S*",
        r"(?:darwaa?z\S*|gate|taa?la|khidki|door|window|lock|दरवाज\S*|ताला|खिड़की)~2 (?:tod|toot|break|breaking|kick|kicking|bang|banging|pee?t|तोड़|टूट|पीट)\S*",
        r"(?:bang|kick|pound)(?:s|ing|ed)? (?:on|at|down)~2 door",
        r"(?:broke|breaking|break|broken|forcing|forced)~1 (?:in|into)(?: (?:my|our|the|his|her))?~1 (?:house|home|flat|room|shop)",
        r"(?:some(?:one|body)|strange man|unknown man)(?: (?:is|has come|came|got))? (?:in|inside|into) (?:my|our|the) (?:house|home|flat|room|apartment)"
        r"(?! (?:is|was|has|had|needs?|fell|got|keeps?|who|with|feels?|died|to|for) )",
        r"(?:ghar|kamr[ae]|घर|कमर[ाे]) (?:mein|me|में) (?:koi|कोई) (?:aa <gone>|aa <raha>|ajnabi|anjaan\S*|chh?[iu]p\S*|आ <gone>|अजनबी|अनजान|छिप\S*|छुप\S*)",
        r"(?:intruders?|burglars?|stranger|robbers?|thie(?:f|ves))~3 (?:in|inside|entered)~2 (?:house|home|flat|room)",
    ),
}
