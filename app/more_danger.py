"""More danger and self-harm rules, brought over from the VeriSahay Basic project.

They only add to the rules in app/rules.py and never replace one. Must not import FastAPI.
STARTER LIST: a clinician must review it before any real use.
"""

from app.text import words

_MANY = r"(?:bah?ut|bohot|bahot|bhot|zyada|jyada|kaafi|kafi)"
_TROUBLE = r"(?:dikkat|takleef|taklif|taqleef|pareshani|problem|mushkil)"
_PERSON = (
    r"(?:he|she|they|person|man|woman|boy|girl|child|baby|kid|father|mother|brother|sister|son|daughter"
    r"|husband|wife|friend|uncle|aunt|driver|rider|someone)"
)
_PLACE = (
    r"(?:house|home|kitchen|building|shop|room|office|school|flat|factory|car|bus|truck|clothes"
    r"|ghar|makaa?n|duka+n|rasoi|kamra|kapde|gaa?di)"
)
_PILLS = r"(?:pills?|tablets?|medicines?|capsules?|goli\S*|dawa\S*)"
_GOLI = r"(?:गोलि\S*|गोली|दवा\S*|टैबलेट)"
_CHEMICAL = (
    r"(?:phenyl|phenol|bleach|acid|harpic|kerosene|pesticide|insecticide|detergent|petrol|keetnashak)"
)
_DEVICE = r"(?:wire|switch|plug|socket|current|fridge|cable|machine)"

# --- self-harm, by meaning
#
# A list of whole phrases missed most new messages. So a word about living near a word about
# giving up counts, in any order.

_LIVING = (
    r"(?:(?:life|living)(?! (?:insurance|savings?|jacket|story|partner|cycle|room|in|at|near|with) )"
    r"|alive|exist(?:ing|ence)?"
    r"|(?:jeen[ae]|jin[ae]|jee?te|zinda reh\S+|jinda reh\S+|zindagi|jindagi|जीन[ाे]|जीते|जिंदा रह\S*"
    r"|जिंदगी|जीवन)(?! (?:bima|beema|insurance|bhar|बीमा|भर) ))"
)
_GIVING_UP = (
    r"(?:(?:done|finished) with|fed up|had enough|(?:tired|sick) of|giv(?:e|ing) up|gave up|hate|hating"
    r"|pointless|meaningless|worthless|useless|unbearable|burden|no (?:meaning|purpose|point|reason|hope|use)"
    r"|not worth|nothing left|(?:dont|do not) deserve|chh?od\S*|kh?atam|khatm|khtm|beka+r|thak\S*|tang|bojh"
    r"|maut|marna|marne|nafrat|ha+r|fayda|faida|matlab|maksad|maqsad|छोड़\S*|खत्म|खतम|बेकार|थक\S*|तंग|बोझ"
    r"|मौत|मरना|मरने|नफरत|हार|फायदा|मतलब|मकसद)"
)
# Too common to count in both directions, so these must come after the word about living.
_NOT_ANY_MORE = r"(?:<no>|mar|kyu?o?n|मर|क्यों)"
_DYING = r"(?:die|dying|death|be dead|being dead)"
_WAY_TO_DIE = (
    r"(?:jumping|hanging|overdos\S+|dying|death|suicide|cutting|drowning myself|jump|die|ending|killing)"
)
_BY_ACCIDENT = r"(?!~3 (?:shaving|cooking|chopping|cutting|by mistake|by accident|accidentally)(?! blade) )"

MORE_DANGER = {
    "self-harm": words(
        rf"{_LIVING}~4 (?:{_GIVING_UP}|{_NOT_ANY_MORE})",
        rf"{_GIVING_UP}~4 {_LIVING}",
        rf"{_DYING}~2 (?:easier|better|peaceful|welcome)|(?:easier|better|rather|prefer|ready|time)~2 {_DYING}",
        r"(?:when|if|after|once) (?:im|i am|i|ive) (?:dead|gone|die|died|not here|not around)",
        r"(?:done|finished|fed up|had enough) (?:with|of) (?:everything|it all)",
        r"(?:want(?:s|ed)?|wish(?:es|ed)?|like|going|needs?)~1 to (?:just )?(?:vanish|disappear|not exist|cease|be dead|be gone|die)",
        rf"(?:think\S*|thought\S*|plan\S*|urge\S*|idea\S*|dream\S*)~1 (?:of|about|to)~1 {_WAY_TO_DIE}",
        r"(?:last|final) (?:message|goodbye|letter|note)(?! (?:from|was|he|she|they|said) )",
        r"(?:goodbye|suicide|farewell) (?:letter|note)|(?:do|doing|done) something~1 to myself",
        r"sui?[cs]+id\S*|(?:kill|killing|hurt|hurting|harm|harming) (?:my|him|her|them|your)sel(?:f|ves)",
        rf"(?:cut|cutting) (?:my|him|her|them)sel(?:f|ves){_BY_ACCIDENT}",
        r"self harm\S*|selfharm\S*|kill my self|hang(?:ing)? (?:my ?self|himself|herself)",
        r"(?:end|ending|take|taking) (?:my|his|her|their)(?: own)? life",
        r"(?:dont|do not|doesnt|does not|didnt) want to (?:live|be alive|be here|exist|wake up|go on|continue|be around)",
        r"(?:never|not) wake up|better off (?:dead|without me|if i)|without me (?:here|around)",
        r"(?:cant|cannot) go on(?! (?:the|a|an|my|our|to|holiday|vacation|trip|leave) )",
        r"(?:cant|cannot) (?:take|do|bear|handle|stand) (?:it|this|life)(?: all)? (?:anymore|any more|any longer)",
        r"(?:cant|cannot) live(?! (?:in|at|near|with|here|there|without) )",
        r"want to (?:end everything|sleep forever)|end(?:ing)? (?:it all|things|everything)",
        r"wish i (?:was|were|wasnt|werent|had never been|could die|would die)(?: never)?(?: (?:dead|alive|born|here))",
        r"wish(?:es)? (?:he|she|they) (?:was|were) (?:dead|never born)|nothing to live for|(?:dont|do not) deserve to (?:live|be alive)|life is over",
        r"(?:want|wish)(?: for)? (?:it all|everything|this|life) (?:to |would )?(?:just )?(?:stop|end|be over)",
        r"pain to (?:stop|end) forever|(?:point|reason|use) (?:of|in|to) (?:live|living|life|being alive|going on)",
        r"i (?:should|would rather)(?: just)? (?:die|be dead|not be alive|not exist)|better if i~1 (?:died|dead|die)",
        r"burden (?:to|on|for) (?:everyone|everybody|my|others|them|all)|i(?:m| am) (?:just )?a burden",
        r"(?:goodbye|good bye|alvida) (?:forever|everyone|world|duniya|sab)|(?:jump|jumping) (?:off|from|in front)",
        r"hamesha ke liye (?:ja|so|chal|chh?od|door)\S*|kabhi (?:na|nahi) uth\S*",
        r"khud ?kh?ushi\S*|pha?a?n?si laga\S*|aa?tma ?hatya",
        r"(?:zinda|jinda) <no> reh\S+|<no> rehna~4 duniya|duniya (?:mein|me)~4 <no>",
        r"apni jaan (?:le|de|lena|dena)\S*|jaan (?:de (?:dunga|dungi|doonga|doongi)|dena chah\S*)",
        r"(?:khud|apne aap) ko (?:kh?atam|khatm|nuksa+n|chot|maar)\S*",
        r"sab(?: ?kuch+h?)? (?:kh?atam|khatm|khtm) (?:kar|karn|karn[aei]|karoo?n|karu|kardu)\S*",
        r"(?:aaj|ab|kal)~1 sab ?(?:kuch+h? )?(?:khatam|khatm)",
        r"marne k[aei] (?:man+|dil|iccha|ich+ha|kh?aya+l|khya+l|vichaa?r|soch)\S*|mere marne",
        r"mar jaa?n[ae] (?:k[ai]|behtar|ach+ha|hi|chah\S*|hai)|mar (?:hi )?jaa?(?:u|un|oo|oon)",
        r"(?:main|mai) marne (?:wala|wali|ja rah\S+|chala|chali)",
        r"(?:marna|maut) (?:behtar|ach+h[ai]|chahiye)|maut (?:aa jaye|chaht\S+)|mere bina (?:sab|log)",
        r"duniya (?:chh?od|se ja|se chala)\S*|(?:jee|ji) ?(?:kar|ke) (?:kya|koi|bhi)|kyu?o?n? (?:jee|ji) rah[ai]",
        r"bojh (?:hoon|hu|hun|ban)|(?:chh?at|pul|building|balcony) se kood\S*",
        r"(?:ze?her|zahar|jahar) (?:kha|pi|pee) (?:l[ou]+n?g\S+|loo?n|lun?)",
        r"हमेशा के लिए (?:जा|सो|चल|छोड़|दूर)\S*|जिंदा नहीं रह\S*|मर जाना|मर (?:ही )?जाऊ\S*|मर जाने क[ाी]",
        r"जी ?(?:कर|के) (?:क्या|कोई|भी)|नहीं रहना~4 दुनिया|दुनिया में~4 नहीं|बोझ (?:हूं|बन)\S*",
        r"(?:आज|अब|कल)~1 सब ?(?:कुछ )?खत्म|सब ?(?:कुछ )?खत्म कर\S*|(?:छत|पुल|बालकनी) से कूद\S*",
        r"जहर (?:खा|पी) लूं\S*|मरने क[ाीे] (?:मन|दिल|इच्छा|ख्याल|खयाल|विचार|सोच)\S*|मेरे मरने",
        r"मौत (?:आ जाए|चाहिए|चाहत\S+)|दुनिया (?:छोड़|से जा|से चल)\S*|मेरे बिना (?:सब|लोग)",
        r"फांसी लगा\S*|अपनी जान (?:ले|दे)\S*|जान (?:दे दूंगा|दे दूंगी|देना चाहत\S+)",
        r"(?:खुद|अपने आप) को (?:खत्म|नुकसान|चोट|मार)\S*",
    ),
    "not breathing": words(
        r"(?:short(?:ness)?|out) of breath|wheez\S*|suffocat\S*|catch (?:my|his|her|their) breath",
        r"(?:struggling|fighting|gasping) for (?:air|breath)|get (?:any |enough )?air",
        r"breath\S*~3 (?:fast|shallow|heavy|hard|weak|slow)|(?:fast|shallow|heavy|weak) breathing",
        rf"(?:sa+ns\S*|sans)~4 (?:<no>|(?:ruk|band|atak|phool|phul|ukhad|chadh|tez|bha+ri|{_TROUBLE})\S*)",
        rf"(?:saas|sas) (?:<no> (?:le|aa|chal)\S*|lene (?:mein|me|main) {_TROUBLE})",
        r"d[au]m~1 ghut\S*|ghutan|haa?nf\S*|hawa <no> (?:mil|aa r)\S*",
        r"सांस~4 (?:नहीं|(?:रुक|बंद|अटक|फूल|उखड़|चढ़|तेज|भारी|तकलीफ|दिक्कत|परेशानी|मुश्किल)\S*)",
        r"दम घुट\S*|घुटन|हांफ\S*|हवा नहीं (?:मिल|आ र)\S*",
    ),
    "unconscious": words(
        r"uncon\S*|not conscious|los(?:t|ing|es) consciousness|black(?:ed)? ?out|faint(?:ed|ing)?",
        r"hosh~4 <no>|hosh kho\S*|(?:uth|hil|jaag|jag) <no>|होश~4 नहीं|होश खो\S*",
    ),
    "chest pain": words(
        r"(?:chest|heart)~4 (?:pain\S*|hurt\S*|tight\S*|pressure|heav\S+|ach(?:e|es|ing))|pain~4 (?:chest|heart)",
        r"(?:s(?:ee|i|e)n[ea]|chh?aa?ti|chest|dil)~4 (?:dard|jakdan)|dard~4 (?:s(?:ee|i|e)ne|chh?aa?ti|chest)",
        r"(?:सीने|सीना|छाती|चेस्ट|दिल)~4 (?:दर्द|जकड़न)|दर्द~4 (?:सीने|छाती)",
    ),
    "weapon": words(
        r"blades?|dagger|machete|bombs?|acid(?!~2 (?:pi|pee|reflux|liya) )|(?:he|she|they|were) shot|shooting",
        r"chaa?k+(?:u|oo)|chhur[ai]|churi|band(?:oo|u)k|tamanch\S*|kulhaa?[dr]i|hathiyar\S*|laa?thi\S*|dand[ae]",
        r"(?:iron |steel )?rods?(?!~2 (?:stuck|inside|went|in|is|through|under|phans\S*|ghus\S*) )|goli (?:maa?r|chal|lag)\S*",
        r"छुर[ीा]|ब्लेड|पिस्टल|लाठी\S*|लाठियां|डंड[ाे]|तमंच[ाे]|हथियार\S*|बम",
    ),
    "death": words(
        r"passed away|(?:he|she) is no more|kill(?:ed|ing|s)|jaan se|dam tod\S*|guzar (?:ga|gy)\S*|chal bas[aei]",
        r"marne (?:wala|wali|wale)|मृत\S*|जान से|दम तोड़\S*|गुजर ग\S+|चल बस\S+",
    ),
    "fire": words(
        rf"smoke~4 (?:coming|filling|everywhere|{_PLACE})|(?:{_PLACE}|{_PERSON})(?: is| are| was)? burning",
        rf"dhua\S*|{_PLACE}~4 jal r\S+|धुआं|धुएं|(?:घर|मकान|दुकान|गाड़ी|रसोई|कमरा|कपड़े)~4 जल र\S+",
    ),
    "poisoning": words(
        rf"(?:drank|drunk|swallow\S*|ate)~1 {_CHEMICAL}|{_CHEMICAL}~4 (?:pi|pee|kha) l\S+|ze?hr|zahr",
        r"chuhe~3 dawa\S*|(?:फिनाइल|फिनायल|कीटनाशक|केरोसिन|हार्पिक)|चूहे~3 दवा\S*",
    ),
    "overdose": words(
        rf"too many~1 {_PILLS}|{_MANY} (?:saar\S+ |sari )?{_PILLS}|(?:neend|nind) ki {_PILLS}~4 kha\S*",
        rf"{_PILLS} {_MANY}|(?:बहुत|ज्यादा|काफी) (?:सारी |सी )?{_GOLI}|{_GOLI} (?:बहुत|ज्यादा)",
    ),
    "drowning": words(
        r"(?:nadi|river|pani|paani|taa?lab|pool|kue?n|kuan|samundar|jheel|nehar|bachch?a|ladka|ladki|dost|bhai)"
        r"~4 (?:doob|dub)\S*",
    ),
    "strangling or choking": words(
        r"(?:grabb?\S*|squeez\S*|press\S*|hands? (?:on|around))~3 (?:neck|throat)|throat~4 (?:stuck|blocked)",
        r"gal[ae]~4 (?:daba|ghon?t)\S*|gale (?:mein|me|main)~4 (?:atak|phan?s|fan?s)\S*",
        r"गल[ाे]~4 (?:दबा|घोंट|घोट)\S*|गले में~4 (?:अटक|फंस)\S*",
    ),
    "electric shock": words(
        rf"electr\S+ shock|shock from~3 {_DEVICE}|{_DEVICE} shock|बिजली क[ाे] (?:झटक\S+|करंट)|बिजली लग\S*",
        r"(?:current|karant|karent|bijli)(?: ka| ke)?~1 (?:lag\S*|maa?r\S*)|bijli k[ae] (?:jhatka|jhatke|current)",
        r"करंट~4 (?:लग|मार)\S*",
    ),
    "stroke": words(r"brain ha?emorrhage|face~4 droop\S*|paraly[sz]\S+|la[kq]wa\S*|(?:muh|munh|mooh) tedh\S*"),
    "snakebite": words(
        r"bitten by~3 snake|snake~4 (?:bit|bitten|bites)|(?:sa+n?m?p) ne~4 (?:kaa?t|das)\S*|सांप~4 (?:काट|डस|डंस)\S*",
    ),
    "seizure": words(r"(?:has|had|got|getting|having) (?:a )?fits?|daur[ae] (?:pad|aa)\S*|दौर[ाे] (?:पड़|आ)\S*"),
    "no heartbeat": words(
        r"(?:cant|cannot|couldnt|not) (?:find|feel|hear)~4 (?:pulse|heart ?beat)|dil (?:band|ruk)\S*",
        r"(?:dhadkan|nabz|nabj|pulse)~4 (?:<no>|band|ruk)\S*|(?:धड़कन|नब्ज|पल्स)~4 (?:नहीं|बंद|रुक)\S*",
    ),
    # New signs. Some still have no guide, see docs/GUIDES_NEEDED.md.
    "gas leak": words(
        r"(?:gas|cylinder)~4 leak\S*|leak\S*~4 gas|smell\S*~4 gas|gas~4 (?:smell|badbu|badboo|bu aa)\S*",
        r"(?:गैस|सिलेंडर)~4 (?:लीक|रिस|बदबू|गंध|महक)\S*",
    ),
    "fallen electric wire": words(
        r"live wires?|electric\S* (?:wire|pole|cable)s?|(?:wire|taar|pole)~4 (?:fallen|fell|gir|toot)\S*",
        r"bijli k[aei] taa?r\S*|बिजली क[ाे] तार\S*|तार~3 (?:गिर|टूट)\S*",
    ),
    "childbirth": words(
        r"in labou?r(?! (?:court|camp) )|labou?r pains?|water (?:has )?(?:broke|broken)|baby is coming|giving birth",
        r"(?:bachch?a|baby) hone wal\S+|delivery (?:hone|ho rahi)\S*|प्रसव\S*|लेबर पेन|बच्चा होने वाल\S+|डिलीवरी हो\S*",
    ),
    "severe allergy": words(
        r"anaphyla\S*|severe allerg\S+|(?:gambhir|gambheer|tez|गंभीर|तेज) (?:allerg\S*|एलर्जी)|swollen (?:throat|tongue|lips?|face)",
        r"(?:throat|tongue|lips?|face)~4 (?:swell\S*|swollen|closing)",
        r"(?:gala|gale|jeebh|zubaan|honth|chehra)~4 (?:sooj|suj)\S*|(?:गला|गले|जीभ|होंठ|चेहरा)~4 सूज\S*",
    ),
}
