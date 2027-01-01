"""Test the tests: break a temporary copy of the project in one place at a time. A test must fail each time.

The project itself is never changed. Run from the project folder:
    python -m scripts.break_on_purpose            all changes, a few minutes
    python -m scripts.break_on_purpose privacy    only changes with this word in the name
    python -m scripts.break_on_purpose "a|b"      or with one of these words
"""

import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue
from typing import NamedTuple

from app import rules

ROOT = Path(__file__).parent.parent
COPIES = 5  # copies that are tested at the same time
LONGEST_SUITE = 900  # seconds, for all tests in one process
LONGEST_RUN = 150  # seconds. A change can also make the tests hang. That is shown as "TOO SLOW", not as caught


class Change(NamedTuple):
    name: str
    file: str
    old: str
    new: str
    first: str  # the test file that should notice it. If it does not, all tests run


CHANGES = [
    # danger rules
    Change("danger: remove a sign (chest pain)", "app/rules.py", '    "chest pain": _compile(', '    "chest pain": _compile(r"zzzz") and _compile(r"zzzz") or _compile(', "test_rules"),
    Change("danger: ignore more_danger.py", "app/rules.py", "for group in (DANGER_SIGNS, MORE_DANGER, BY_MEANING, FOR_GUIDES, TWO_PARTS) if", "for group in (DANGER_SIGNS, BY_MEANING, FOR_GUIDES, TWO_PARTS) if", "test_more_danger"),
    Change("danger: ignore danger_by_meaning.py", "app/rules.py", "for group in (DANGER_SIGNS, MORE_DANGER, BY_MEANING, FOR_GUIDES, TWO_PARTS) if", "for group in (DANGER_SIGNS, MORE_DANGER, FOR_GUIDES, TWO_PARTS) if", "test_by_meaning"),
    Change("danger: do not read chat spelling", "app/rules.py", "if (full := expand(text)) != text:", "if (full := text) != text:", "test_by_meaning"),
    Change("danger: every message about an object is calm", "app/rules.py", "_OBJECT_WORDS.issuperset(text.split())", "True", "test_phase1_last_fixes"),
    Change("danger: a cut is never serious", "app/rules.py", "    if _SERIOUS_CUT.search(rest):\n        return True", "    if _SERIOUS_CUT.search(rest):\n        return False", "test_small_cuts"),
    Change("danger: forget child abuse", "app/rules.py", "    if _hurts_a_child(rest) or", "    if", "test_harm_and_child"),
    Change("danger: forget the wish to harm others", "app/rules.py", "    if harm:\n        found.append(HARM_TO_OTHERS)", "    if False:\n        found.append(HARM_TO_OTHERS)", "test_harm_and_child"),
    Change("danger: victims get the self-harm reply", "app/rules.py", '    if "self-harm" in found and _is_only_possible_self_harm(text):', "    if False:", "test_by_meaning"),
    Change("text: invisible characters split words", "app/text.py", 'if unicodedata.category(sign) != "Cf"', "if True", "test_attacks"),
    Change("text: an emoji is no sign any more", "app/text.py", '("emoji " if emoji else "")', '""', "test_small_cuts"),
    # urgency
    Change("urgency: critical becomes urgent", "app/core.py", '        return "critical", "right_now"', '        return "urgent", "right_now"', "test_chat"),
    Change("urgency: unclear becomes normal", "app/core.py", '("normal" if old_and_known else "urgent")', '("normal" if old_and_known or incident_type == "unknown" else "urgent")', "test_chat"),
    Change("urgency: a session forgets its danger", "app/core.py", "dict.fromkeys([*before.danger_signs, *new_signs,", "dict.fromkeys([*new_signs,", "test_chat"),
    Change("urgency: old abuse at home becomes normal", "app/core.py", 'incident_type not in ("unknown", "domestic_violence")', 'incident_type not in ("unknown",)', "test_chat"),
    Change("urgency: no to a safety question is ignored", "app/core.py", "        signs.append(NOT_SAFE)", "        pass", "test_conversations"),
    Change("urgency: no to awake and breathing is ignored", "app/core.py", '    if answers.get("awake") == "no":', "    if False:", "test_conversations"),
    Change("urgency: heavy bleeding answer is ignored", "app/core.py", 'if answers.get("heavy_bleeding") == "yes" or answers.get("object_stuck") == "yes":', 'if answers.get("object_stuck") == "yes":', "test_conversations"),
    # replies and contacts
    Change("contacts: 112 is not first when critical", "app/core.py", "        return [EMERGENCY, *(contact for contact in contacts if contact != EMERGENCY)]", "        return contacts", "test_chat"),
    Change("contacts: swap 1930 and 112 for fraud", "app/contacts.py", '"cyber_fraud": [CYBER_FRAUD, EMERGENCY]', '"cyber_fraud": [EMERGENCY, CYBER_FRAUD]', "test_contacts"),
    Change("contacts: a wrong digit", "app/contacts.py", '_contact("14416"', '_contact("14417"', "test_contacts"),
    Change("contacts: no 14416 for an overdose", "app/core.py", '_MAY_NEED_COUNSELLOR = {"overdose", ', "_MAY_NEED_COUNSELLOR = {", "test_phase1_last_fixes"),
    Change("contacts: no 14416 in the unknown reply", "app/contacts.py", "UNKNOWN: list[Contact] = [EMERGENCY, MENTAL_HEALTH]", "UNKNOWN: list[Contact] = [EMERGENCY]", "test_conversations"),
    Change("contacts: child abuse without 1098", "app/contacts.py", "CHILD_ABUSE: list[Contact] = [EMERGENCY, CHILD]", "CHILD_ABUSE: list[Contact] = [EMERGENCY]", "test_harm_and_child"),
    Change("reply: always speaks to the user", "app/core.py", '    "other": "medical_emergency",', '    "other": "medical_self",', "test_conversations"),
    Change("reply: press on a stuck object", "app/core.py", "    if result.session.stuck and result.reply_key in PRESS_STEP:", "    if False:", "test_conversations"),
    Change("reply: no refusal for hiding evidence", "app/core.py", '        return "refusal"\n', '        return "unknown"\n', "test_chat"),
    Change("reply: self-harm is not first", "app/core.py", '    if "self-harm" in session.danger_signs:\n        # Somebody', "    if False:\n        # Somebody", "test_conversations"),
    Change("reply: discreet mode is lost", "app/core.py", "        discreet=before.discreet\n        or", "        discreet=False\n        or", "test_chat"),
    Change("question: ask again after an answer", "app/core.py", "    skip = session.answered | (session.asked & _ASK_ONCE)", "    skip = session.asked & _ASK_ONCE", "test_long_conversations"),
    Change("question: ask again if the user feels safe", "app/core.py", "    skip = session.answered | (session.asked & _ASK_ONCE)", "    skip = session.answered", "test_conversations"),
    Change("question: a late triage saves answers", "app/core.py", "replace(result.keep, answered=before.answered, ai=notes, now=newest, pending=pending)", "result.keep", "test_long_conversations"),
    # privacy
    Change("privacy: log the message", "app/core.py", "    small_cut = _is_small_cut(request, before)\n", "    logger.warning(request.message)\n    small_cut = _is_small_cut(request, before)\n", "test_http"),
    Change("privacy: log the address in the request line", "app/middleware.py", '"trace_id=%s method=%s route=%s status=%s ms=%d",\n                trace_id,', '"trace_id=%s method=%s route=%s status=%s ms=%d",\n                f"{trace_id} {scope.get(\'client\')} {scope[\'path\']}",', "test_http"),
    Change("privacy: crash log with the error text", "app/middleware.py", "trace_id_of(scope), type(exc).__name__, _where(exc)", "trace_id_of(scope), repr(exc), _where(exc)", "test_http"),
    Change("privacy: validation error repeats the input", "app/core.py", '    if error["type"] == "extra_forbidden":\n        return "unknown field"', '    if error["type"] == "extra_forbidden":\n        return str(error["loc"])', "test_errors"),
    Change("privacy: store the session ID itself", "app/store.py", 'return hashlib.sha256(session_id.encode("utf-8", "surrogatepass")).hexdigest()', "return session_id", "test_store"),
    Change("privacy: deleted rows stay in the file", "app/store.py", "PRAGMA secure_delete = ON", "PRAGMA secure_delete = OFF", "test_store"),
    Change("privacy: the mask does nothing", "app/privacy.py", "    plain, places = _read(message)\n", "    return message\n    plain, places = _read(message)\n", "test_privacy"),
    Change("privacy: the mask forgets Aadhaar", "app/privacy.py", '(_AADHAAR, "AADHAAR"), ', "", "test_privacy"),
    Change("privacy: the mask hides helplines", "app/privacy.py", "if _digits(parts) in HELPLINES or all(", "if False and all(", "test_privacy"),
    Change("privacy: the mask reads only normal digits", "app/privacy.py", "        return str(unicodedata.digit(sign))", "        return sign", "test_privacy"),
    # first aid guides
    Change("guides: two guides are fine", "app/guide_rules.py", "    if len(guides) != 1:", "    if not guides:", "test_guides"),
    Change("guides: other dangers do not matter", "app/guide_rules.py", "    if guide not in _ALWAYS and not signs", "    if False and not signs", "test_guides"),
    Change("guides: the age of a choking child does not matter", "app/guide_rules.py", '        return "choking_child"', '        return "choking"', "test_guides"),
    Change("guides: low sugar without diabetes", "app/guide_rules.py", 'if "low blood sugar" in signs and "diabetes" in guides:', 'if "low blood sugar" in signs:', "test_guides"),
    Change("guides: poison is always an accident", "app/guide_rules.py", "        if _BY_ACCIDENT.search(text) or _SMALL_CHILD.search(text):", "        if True:", "test_guides"),
    Change("guides: look-alikes count", "app/guide_rules.py", "_LOOK_ALIKE.sub(' ', text)", "text", "test_guides"),
    Change("guides: the user hits their own back", "app/guide_rules.py", 'if who == "self" and guide in _ONLY_FOR_HELPERS', "if False and guide in _ONLY_FOR_HELPERS", "test_guides"),
    Change("guides: 112 is not added", "app/core.py", "    if EMERGENCY.number not in texts[0]:", "    if False:", "test_guides"),
    Change("guides: call from inside the gas", "app/core.py", 'if result.urgency != "critical" or key == "gas_leak":', 'if result.urgency != "critical":', "test_guides"),
    Change("guides: a large burn is not serious", "app/core.py", '        signs["serious burn"] = None', "        pass", "test_guides"),
    Change("guides: the 2027 rule is shown now", "app/core.py", ">= _NEW_FRAUD_RULE", ">= date(2020, 1, 1)", "test_guides"),
    Change("guides: a step without a source is fine", "app/sources.py", "    known = all(step and set(step)", "    known = True or all(step and set(step)", "test_sources"),
    Change("guides: an old injury with a guide is normal", "app/core.py", "session.small_cut or session.hints - guide_rules.NOT_A_GUIDE or rules", "session.small_cut or rules", "test_guides"),
    Change("guides: the patient reads about someone else", "app/core.py", "        by_language = FOR_THE_USER.get(result.reply_key, by_language)", "        pass", "test_guides"),
    Change("guides: a later message is read alone", "app/core.py", "    return signs | dict.fromkeys(danger_for_guides.signs_after(before.hints, text, kind))", "    return signs", "test_later_messages"),
    Change("guides: no sound means not a baby", "app/questions.py", 'if question == "under_one" and _NOT', 'if False and _NOT', "test_conversations_60"),
    Change("urgency: an old date makes a problem of today old", "app/rules.py", "    if _ONGOING.search(rest) or _PRESENT.search(rest):", "    if _ONGOING.search(rest):", "test_old_dates"),
    Change("store: a break gives a session more time", "app/store.py", "                self._memory.replace(key, session)", "                self._memory.save(key, session)", "test_store"),
    Change("store: a session deleted elsewhere comes back", "app/store.py", "                self._memory.delete(key)  #", "                pass  #", "test_store"),
    Change("text: unusual spellings are not read", "app/rules.py", "    if (spelled := respell(full)) != full:", "    if (spelled := full) != full:", "test_spelling"),
    Change("text: joined words are not split", "app/spelling.py", "    if len(word) > 5 and word not in _LEAVE", "    if False and word not in _LEAVE", "test_spelling"),
    Change("text: everyday words are respelled", "app/spelling.py", "    if word in _LEAVE or not", "    if not", "test_spelling"),
    # the guides and answers of 24 December 2026
    Change('guides: no eye step after a chemical burn', 'app/core.py', '    if key == "chemical_burn" and "chemical_eye" in result.session.hints:', '    if False:', 'test_new_guides'),
    Change('guides: an acid attack loses the violence steps', 'app/core.py', '    if key in guide_rules.CHEMICALS and result.session.incident_type in ("violence", "domestic_violence"):', '    if False:', 'test_new_guides'),
    Change('guides: acid is never a burn after violence', 'app/core.py', '    if (guide := _guide(session)) in guide_rules.CHEMICALS:', '    if (guide := _guide(session)) and False:', 'test_new_guides'),
    Change('guides: every acid is an accident', 'app/guide_rules.py', '    return bool(_SPILLED.search(text)) and not (_THROWN', '    return True or not (_THROWN', 'test_new_guides'),
    Change('guides: a threat with acid gets first aid', 'app/guide_rules.py', '    if not _THREAT.search(text):', '    if True:', 'test_new_guides'),
    Change('guides: the inhaler comes before 112', 'app/core.py', '(result.reply_key == "asthma_attack" or call_first)', 'call_first', 'test_new_guides'),
    Change('guides: no inhaler is no danger', 'app/core.py', '    if answers.get("has_inhaler") == "no":', '    if False:', 'test_new_guides'),
    Change('guides: a nosebleed after a hit stays a nosebleed', 'app/guide_rules.py', '        guides = guides - {"nosebleed"}', '        guides = guides - {"head_injury"}', 'test_new_guides'),
    Change('guides: blood from the mouth is a nosebleed', 'app/guide_rules.py', '_NOSEBLEED.search(text) and not _NOT_ONLY_THE_NOSE.search(text)', '_NOSEBLEED.search(text)', 'test_new_guides'),
    Change('guides: a swallowed object and no air is no choking', 'app/guide_rules.py', '    return found | ({"choking"} if "age_over_one" in found else {"choking_child"})', '    return found', 'test_new_guides'),
    Change('guides: a hand in a machine is cut off', 'app/guide_rules.py', '"amputation or crush" in signs and _CUT_OFF.search(text)', '"amputation or crush" in signs', 'test_new_guides'),
    Change('guides: a man of 40 is an ill baby', 'app/danger_two_parts.py', '(?! (?:baad|bad|andar|liye|pehle|बाद|अंदर|लिए|पहले) ))"', '|pehle|ago|पहले)"', 'test_new_guides'),
    Change('guides: electricity wins over gas', 'app/guide_rules.py', '        guides = {"gas_leak"} if "gas_leak" in wins else wins', '        guides = wins', 'test_guides'),
    Change('guides: a seizure in the water hides the warning', 'app/guide_rules.py', '    if "drowning" in guides:\n        guides = guides - {"seizure"}', '    if False:\n        guides = guides - {"seizure"}', 'test_guides'),
    Change('reply: acid at home is not violence at home', 'app/rules.py', '        rf"{_FAMILY}~2 (?:thr[eo]w', '        rf"zzz{_FAMILY}~2 (?:thr[eo]w', 'test_new_guides'),
    Change('reply: a witness is told it is not their fault', 'app/core.py', '"witness" in session.hints and "victim" not in session.hints', 'False', 'test_small_fixes'),
    Change('reply: a victim gets the text for a witness', 'app/core.py', '"witness" in session.hints and "victim" not in session.hints', '"witness" in session.hints', 'test_small_fixes'),
    Change('reply: a child that gave the age first is an adult', 'app/core.py', '    if "user_is_child" in before.hints and rules.hurts', '    if False and rules.hurts', 'test_small_fixes'),
    Change('reply: a lost child is unknown', 'app/core.py', '    if rules.child_is_missing(message):', '    if False:', 'test_small_fixes'),
    Change('reply: nobody answers and the app does not notice', 'app/core.py', '    if rules.nobody_answers_112(message):', '    if False:', 'test_small_fixes'),
    Change('reply: a question about the chat hides a danger', 'app/core.py', '    if not new_signs and rules.asks_about_this_chat(message)', '    if rules.asks_about_this_chat(message)', 'test_attack_round'),
    Change('reply: shame after a fraud is not seen', 'app/core.py', '    if _sad_too(result) and MENTAL_HEALTH not in contacts:', '    if False:', 'test_small_fixes'),
    Change('reply: the rights are not shown', 'app/core.py', '*rules.rights_that_fit(message)]))', ']))', 'test_small_fixes'),
    Change('contacts: 181 is missing next to self-harm', 'app/core.py', '[*SELF_HARM, WOMEN] if', 'SELF_HARM if', 'test_small_fixes'),
    Change('contacts: help alone has no 14416', 'app/core.py', '        contacts = UNKNOWN  # "help"', '        pass  # "help"', 'test_small_fixes'),
    Change('danger: a call for help is not critical', 'app/rules.py', '    if _ONLY_A_CALL.fullmatch(text):', '    if False:', 'test_small_fixes'),
    Change('danger: every message with help is critical', 'app/rules.py', '_ONLY_A_CALL.fullmatch(text)', '_ONLY_A_CALL.match(text)', 'test_small_fixes'),
    Change('privacy: the answer about the chat promises too much', 'app/replies.py', 'This cannot clear the history of your browser.', 'This also clears the history of your browser.', 'test_small_fixes'),
    Change('guides: repeat the wrong step', 'app/core.py', '{2 + added}', '2', 'test_new_guides'),
    # sources, store and limits
    Change("sources: an old source is fine", "app/sources.py", "<= MAX_AGE_DAYS[self.kind]", "<= 10_000", "test_sources"),
    Change("sources: a guide without a checker is fine", "app/sources.py", "bool(self.checked_by.strip() and self.links)", "bool(self.links)", "test_sources"),
    Change("sources: 112 can be switched off", "app/sources.py", "if contact == EMERGENCY or contact.number", "if contact.number", "test_sources"),
    Change("sources: REQUIRE_REVIEW does nothing", "app/core.py", "only_emergency_reply=SETTINGS.require_review and", "only_emergency_reply=False and", "test_sources"),
    Change("store: a session never expires", "app/store.py", "(now - LIFETIME,)", "(0,)", "test_store"),
    Change("store: a database error stops the help", "app/store.py", "        except FILE_ERRORS as error:", "        except ZeroDivisionError as error:", "test_store"),
    Change("store: DELETE does not delete the row", "app/store.py", 'self._open().execute("DELETE FROM sessions WHERE key = ?", (key,))', "pass", "test_store"),
    Change("store: changes are never written", "app/store.py", 'self._open().execute("COMMIT")', 'self._open().execute("ROLLBACK")', "test_store"),
    Change("store: memory sessions never expire", "app/sessions.py", "LIFETIME = 3600", "LIFETIME = 360000", "test_chat"),
    Change("limits: no limit for requests", "app/limits.py", "        return 0 if allowed else", "        return 0 if True else", "test_limits"),
    Change("limits: any body size", "app/limits.py", "        if len(body) > most:", "        if False:", "test_limits"),
    Change("limits: contacts are limited too", "app/limits.py", 'scope["method"] in ("GET", "HEAD")', 'scope["method"] == "HEAD"', "test_limits"),
    Change("limits: trust a forged address", "app/limits.py", '        address = scope["client"][0] if scope.get("client") else "unknown"', '        address = Headers(scope=scope).get("x-forwarded-for") or scope["client"][0]', "test_limits"),
    # changed after the second review
    Change("review: a stranger is strangling", "app/rules.py", "    if _STRANGLING in found and _STRANGLING not in", "    if False and _STRANGLING not in", "test_second_review"),
    Change("review: a stranger stays strangling", "app/rules.py", "        found.remove(_STRANGLING)", "        pass", "test_second_review"),
    Change("review: an old stranger case is normal", "app/core.py", ' or rules.says_strange(request.message)', "", "test_second_review"),
    Change("errors: a too long message gets no 112", "app/core.py", 'error["type"] == "string_too_long" and', "False and", "test_errors"),
    Change("review: fraud by a stranger is medical", "app/rules.py", '    signs = _listed_signs(_STRANGE.sub(" ", text))', "    signs = _listed_signs(text)", "test_second_review"),
    Change("review: control at home is not abuse", "app/rules.py", '(?:{_ABUSE}|{_CONTROL})",', '(?:{_ABUSE})",', "test_second_review"),
    Change("review: in-laws only close to the word", "app/rules.py", 'rf"in ?laws~8 {_ABUSE}|(?:sas', 'rf"(?:sas', "test_second_review"),
    Change("review: online payment is not fraud", "app/rules.py", '        rf"{_ONLINE}~5 {_PAYING}|{_PAYING}~5 {_ONLINE}",\n', "", "test_second_review"),
    Change("review: a child in simple words", "app/rules.py", '    r"(?:bad|dirty|wrong|weird) (?:things?|stuff) (?:to|with) (?:me|my)",\n', "", "test_second_review"),
    Change("review: blackmail is not violence", "app/rules.py", r"|blackmail\S*|ब्लैकमेल\S*", "", "test_second_review"),
    Change("review: pushing is not violence", "app/rules.py", "(?:push|shov|drag|grabb?)(?:es|ed|ing|ged|ging) (?:me", "(?:zzzz)(?:es|ed|ing|ged|ging) (?:me", "test_second_review"),
    Change("review: touching is not violence", "app/rules.py", "(?:touching|touched|groped|groping) (?:me|her)", "(?:groped|groping) (?:me|her)", "test_attack_round"),
    Change("review: down and no answer", "app/danger_by_meaning.py", '        rf"{_IS_DOWN}~6 {_NO_ANSWER}|{_NO_ANSWER}~6 {_IS_DOWN}",\n', "", "test_second_review"),
    Change("review: a row with an unknown support", "app/store.py", '    "support": get_args(Support),\n', "", "test_store"),
    Change("review: a row with a wrong yes or no", "app/store.py", "if not all(isinstance(values[name], bool) for name in _YES_OR_NO):", "if False:", "test_store"),
    Change("review: only the last piece of a body", "app/limits.py", '"body": bytes(body)', '"body": message["body"]', "test_limits"),
    Change("review: abuse at home gets the normal call sentence", "app/core.py", 'return "domestic_violence" if "domestic_violence" in (result.session.incident_type, whole.session.incident_type) else otherwise', "return otherwise", "test_chat"),
    Change("errors: 500 without 112", "app/core.py", 'f"Something went wrong. {_IN_EMERGENCY}"', '"Something went wrong."', "test_failures"),
    Change("errors: 429 without 112", "app/core.py", 'f"Too many requests. Please wait and try again. {_IN_EMERGENCY}"', '"Too many requests. Please wait and try again."', "test_limits"),
    # the AI: consent, child, mask, time limit, joining
    Change("language: a short reply is read alone", "app/core.py", "(found if is_clear else before.language)", "(found if is_clear else None)", "test_chat_language"),
    Change("language: a clear message does not switch", "app/core.py", "(found if is_clear else before.language)", "(before.language or (found if is_clear else None))", "test_chat_language"),
    Change("language: the button is forgotten", "app/core.py", "return request.language or (found", "return (found", "test_chat_language"),
    Change("language: a new chat is not new any more", "app/core.py", "replace(before, language=None) == Session()", "before == Session()", "test_attack_round"),
    Change("ai: health always says yes", "app/core.py", '"ai_available": AI is not None', '"ai_available": True', "test_health"),
    Change('ai: asked without consent', 'app/core.py', 'if AI is None or not request.allow_ai or', 'if AI is None or', 'test_ai_chat'),
    Change('ai: asked although the reply is already critical', 'app/core.py', 'not request.allow_ai or result.urgency == "critical":', 'not request.allow_ai:', 'test_ai_chat'),
    Change('ai: asked for a child that the rules noticed', 'app/core.py', 'return "user_is_child" not in result.keep.hints and not', 'return not', 'test_ai_chat'),
    Change('ai: asked again after the AI noticed a child', 'app/core.py', 'result.keep.hints and not result.keep.ai.child', 'result.keep.hints', 'test_ai_chat'),
    Change('ai: the message is not masked', 'app/core.py', 'AI.read(privacy.mask(message))', 'AI.read(message)', 'test_ai_chat'),
    Change('ai: the store is locked while the AI reads', 'app/core.py', '    labels = _ask_ai(request.message) if ask else None\n', '    with SESSIONS.transaction():\n        labels = _ask_ai(request.message) if ask else None\n', 'test_ai_chat'),
    Change('ai: a change by another message is lost', 'app/core.py', '_add_labels(request, now or kept, result, labels)', '_add_labels(request, kept, result, labels)', 'test_ai_chat'),
    Change('ai: a deleted chat comes back', 'app/core.py', '            if now:  #', '            if True:  #', 'test_ai_chat'),
    Change('ai: a failure is not reported', 'app/core.py', 'fallback or (ask and labels is None)', 'fallback', 'test_ai_chat'),
    Change('ai: unclear is ignored', 'app/core.py', 'if labels and labels.unclear and', 'if False and', 'test_ai_chat'),
    Change('ai: takes away a question that finds danger', 'app/core.py', '        shown = own  #', '        pass  #', 'test_ai_chat'),
    Change('ai: the error text is logged', 'app/core.py', '"ai=failed error=%s", type(error).__name__', '"ai=failed error=%s", error', 'test_ai_chat'),
    Change('ai: joining drops the signs of the rules', 'app/joining.py', 'dict.fromkeys([*session.danger_signs, *notes.signs])', 'dict.fromkeys(notes.signs or session.danger_signs)', 'test_ai_chat'),
    Change('ai: joining drops earlier signs of the AI', 'app/joining.py', 'signs=tuple(dict.fromkeys([*notes.signs, *signs])),', 'signs=tuple(signs),', 'test_ai_chat'),
    Change('ai: a guide replaces the guide of the rules', 'app/joining.py', 'session.danger_signs, session.who) is None', 'session.danger_signs, session.who) is None or True', 'test_ai_chat'),
    Change('ai: a guide for a danger is not a danger', 'app/joining.py', 'if labels.guide in SIGN_OF_GUIDE:', 'if False:', 'test_ai_chat'),
    Change('ai: may choose the sugar and poisoning guides', 'app/joining.py', 'ONLY_BY_RULES = {"low_sugar", "poisoning"}', 'ONLY_BY_RULES = {"zzzz"}', 'test_ai_chat'),
    Change('ai: a child with violence does not get 1098', 'app/joining.py', '        signs.append(rules.CHILD_ABUSE)', '        pass', 'test_ai_chat'),
    Change('ai: a hidden character protects a number from the mask', 'app/privacy.py', '    message = visible(message)', '    message = str(message)', 'test_privacy'),
    Change('ai: Google may keep a log', 'app/ai/gemini.py', 'store=False', 'store=None', 'test_ai_gemini'),
    Change('ai: the time limit is ignored', 'app/ai/guard.py', 'done.wait(self._seconds)', 'done.wait(self._seconds * 20)', 'test_ai_guard'),
    Change('ai: no pause after failures', 'app/ai/guard.py', 'if self._failures >= FAILURES_BEFORE_PAUSE:', 'if False:', 'test_ai_guard'),
    Change('ai: no daily limit', 'app/ai/guard.py', 'if len(self._calls) >= self._per_day:', 'if False:', 'test_ai_guard'),
    Change('ai: no limit for a minute', 'app/ai/guard.py', 'if len(self._calls) >= self._per_minute and', 'if False and', 'test_ai_guard'),
    Change('ai: hanging calls use up all threads', 'app/ai/guard.py', 'if not self._slots.acquire(blocking=False):', 'if False:', 'test_ai_guard'),
]

CHANGES += [
    Change("text: typos in English danger words are not read", "app/spelling.py", " or _TYPOS.get(word)", "", "test_spelling"),
    Change("text: a real word next to a danger word is changed", "app/spelling.py", "if typo not in _REAL_WORDS and typo not in _ENGLISH", "", "test_spelling"),
    Change("danger: the attacker comes back and nothing happens", "app/danger_for_guides.py", 'if incident_type in ("violence", "domestic_violence") and', "if False and", "test_watched"),
    Change("guides: do not touch loses against another guide", "app/guide_rules.py", "    if wins := guides & _WINS:", "    if wins := set():", "test_guide_harm"),
    Change("danger: a knife named later is pressed on", "app/core.py", '"bleeding" in before.danger_signs),', "False),", "test_guide_harm"),
    Change("guides: a cloth is pressed on a bleeding mouth", "app/core.py", ' and "bleeds_inside" not in result.session.hints', "", "test_bleeding_inside"),
    Change("guides: fear of water days after a bite gets 'wash it'", "app/danger_for_guides.py", 'and _ILL_AFTER_A_BITE.search(text)', "and False", "test_late_signs"),
    Change("guides: lightning in Hindi gets 'do not touch'", "app/guide_rules.py", "if _LIGHTNING.search(text) and", "if False and", "test_two_meanings"),
    Change("danger: 'I took pills' after a fraud is ignored", "app/core.py", "if after_a_shock and", "if False and", "test_first_and_later"),
    Change("danger: 'I did it on purpose' is ignored", "app/core.py", "if hurt and danger", "if False and danger", "test_first_and_later"),
    Change("danger: pills after sadness are ignored", "app/core.py", "if before.support and danger_for_guides", "if False and danger_for_guides", "test_first_and_later"),
    Change("guides: poison 'by mistake' in a later message", "app/core.py", "if guide_rules.poison_by_accident(before.danger_signs, message):", "if False:", "test_first_and_later"),
    Change("danger: 'it bit me' after a snake is ignored", "app/danger_for_guides.py", 'if "snake_near" in hints and', "if False and", "test_first_and_later"),
    Change("danger: getting worse after an accident is ignored", "app/danger_for_guides.py", 'if incident_type == "road_accident" and _WORSE', "if False and _WORSE", "test_first_and_later"),
    Change("guides: a burn from electricity is cooled with water", "app/danger_for_guides.py", 'if "burn" in hints and _FROM', "if False and _FROM", "test_first_and_later"),
    Change("guides: a burn with ice or toothpaste on it gets no burn guide", "app/guide_rules.py", "(?:ice|toothpaste|tooth paste|", "(?:zzz|", "test_burn_words"),
    Change("danger: 'he cnt breath' is not corrected", "app/spelling.py", '"cnt": "cant", ', "", "test_typed_in_panic"),
    Change("incident: 'he is asleep, he hit me' does not start the discreet mode", "app/rules.py", "(?:asleep|sleeping|back|be back|hear|come back)(?: ", "(?:zzz)(?: ", "test_watched_in_hindi"),
    Change("reply: somebody who does not wake up gets the self-harm text", "app/core.py", 'if session.who != "self" and "not_awake" in', "if False and not", "test_not_awake"),
    Change("guides: a stick for a child in a bucket", "app/guide_rules.py", "    if _SMALL_WATER.search(text):", "    if False:", "test_text_fits"),
    Change("guides: high sugar gets the guide that gives sugar", "app/guide_rules.py", 'if "high_sugar" in guides:', "if False:", "test_high_sugar"),
    Change("danger: poison after a fight counts as an attack", "app/rules.py", "if _HARMED_SELF.search(text):", "if False:", "test_high_sugar"),
    Change("danger: a child gives the age later and nothing happens", "app/core.py", 'if before.incident_type in ("violence", "domestic_violence") and rules', "if False and rules", "test_watched"),
    Change("danger: a phone that falls counts as a person", "app/rules.py", '"serious injury": _compile(THING_FELL),', "", "test_panic"),
]

CHANGES += [
    Change("page: the 112 button is gone", "web/index.html", 'href="tel:112"', 'href="#"', "test_web_page"),
    Change("page: the not-reviewed line is gone", "web/texts.js", "Not reviewed by a doctor. In danger", "In danger", "test_web_page"),
    Change("page: the child helpline is gone", "web/index.html", 'href="tel:1098"', 'href="#"', "test_web_page"),
    Change("page: a measured result looks better", "web/about.html", "6 / 32", "16 / 32", "test_web_page"),
    Change("page: the place is asked for without a tap", "web/place.js", 'byId("place-ask").addEventListener("click", askForPlace);', "askForPlace();", "test_web_page"),
    Change("page: the place goes to the server", "web/place.js", "  const parent = byId(", "  post(map);\n  const parent = byId(", "test_web_page"),
    Change("page: the AI is on without agreement", "web/app.js", "aiAgreed = agreed;", "aiAgreed = true;", "test_web_page"),
    Change("page: the offline copy takes more than reading", "web/sw.js", 'if (event.request.method !== "GET") return;', "", "test_web_page"),
    Change("page: the quiet mode keeps the offline copy", "web/app.js", "  clearPlace();\n  forgetOfflineCopy();\n", "  clearPlace();\n", "test_page_in_browser"),
    Change("page: details after a choice lower the urgency", "web/app.js", 'urgency !== "critical" && floor &&', "false &&", "test_page_in_browser"),
    Change("page: fraud steps stay when somebody does not breathe", "web/app.js", 'shown?.urgency === "critical") return;', "shown) return;", "test_page_in_browser"),
    Change("page: Back finds the page after Hide", "web/common.js", "    event.preventDefault();\n    location.replace(link.href);\n", "", "test_page_in_browser"),
    Change("offline copy: stays after Hide during loading", "web/sw.js", "if (!open.length) forgotten = true;", "", "test_page_in_browser"),
    Change("abuse: a scream because of gas or fire counts as abuse", "app/rules.py", " or _ANOTHER_REASON.search(text)", "", "test_indirect_abuse"),
    Change("abuse: fraud by a stranger counts as abuse at home", "app/indirect_abuse.py", "if looks_like_fraud and", "if False and", "test_indirect_abuse"),
    Change("fair test: a second score in the same folder", "scripts/fair_test.py", 'path.parent.glob("*.fair_score.json")', "[]", "test_fair_test"),
    Change("page: messages are stored", "web/app.js", '  box.value = "";\n', '  box.value = "";\n  localStorage.last = message;\n', "test_web_page"),
    Change("page: text goes in as HTML", "web/common.js", "if (text) element.textContent = text;", "if (text) element.innerHTML = text;", "test_web_page"),
    Change("page: a phone number may break", "web/style.css", "flex: none; white-space: nowrap;", "", "test_web_page"),
    Change("page: violence at home has pictures", "web/app.js", "if (known?.[0] && !isQuiet())", "if (known?.[0])", "test_page_in_browser"),
    Change("page: danger shows all steps at once", "web/app.js", 'urgency !== "critical" || isQuiet()', "true", "test_page_in_browser"),
    Change("page: a voice from a server may read", "web/app.js", ".filter((voice) => voice.localService)", "", "test_web_page"),
    Change("page: a script from outside", "web/index.html", 'src="app.js"', 'src="https://example.com/app.js"', "test_web_page"),
]

# Two emergencies in one chat, and an unknown label of an AI.
CHANGES += [
    Change("second: a second incident is not noticed", "app/core.py", "    if choice == \"new\":\n        return alone", "    if choice == \"new\":\n        return None", "test_second_incident"),
    Change("second: the urgency of the first incident is forgotten", "app/core.py", "    if _LEVEL[whole.urgency] > _LEVEL[newest.urgency]:", "    if False:", "test_second_incident"),
    Change("second: quiet mode is lost", "app/core.py", "discreet=newest.session.discreet or whole.session.discreet", "discreet=newest.session.discreet", "test_second_incident"),
    Change("second: a danger of the second incident is lost", "app/core.py", "    signs = (*session.danger_signs, *found)", "    signs = session.danger_signs", "test_second_incident"),
    Change("second: 112 is not named after a critical first incident", "app/core.py", 'or call_first) and result.urgency', 'or False) and result.urgency', "test_second_incident"),
    Change("second: money comes before a danger", "app/core.py", '    if whole.urgency == "critical" and newest.reply_key == "cyber_fraud":', "    if False:", "test_second_incident"),
    Change("second: self-harm is replaced", "app/second_incident.py", '    if signs & {"self-harm", rules.CHILD_ABUSE}:', "    if False:", "test_second_incident"),
    Change("second: a bite comes before somebody who does not breathe", "app/second_incident.py", "    if signs & _CANNOT_BREATHE and alone not in _PROTECT:", "    if False:", "test_second_incident"),
    Change("second: a burn takes the user out of violence", "app/second_incident.py", '    if after_violence and (alone in _SYMPTOMS or alone in ("burn", *_CHEMICALS)):', "    if False:", "test_second_incident"),
    Change("second: a detail of an accident counts as new", "app/second_incident.py", '    if chat.incident_type == "road_accident" and alone in _SYMPTOMS:', "    if False:", "test_second_incident"),
    Change("second: the gas rules are replaced", "app/second_incident.py", "    if shown in _PROTECT or", "    if False or", "test_second_incident"),
    Change("second: a restart forgets it", "app/store.py", '            values["now"] = _from_text(json.dumps(newest))\n            if', '            values["now"] = None\n            if False and', "test_second_incident"),
    Change("second: triage loses an open question", "app/core.py", "pending = before.now.pending or pending", "pass", "test_second_incident"),
    Change("second: the helpline for women is lost", "app/core.py", "        contacts = [*contacts, WOMEN]\n    if _MAY", "        pass\n    if _MAY", "test_second_incident"),
    Change("ai: an unknown label counts as a broken answer", "app/ai/answer.py", 'raise ReadError("unknown_label")', 'raise ReadError("bad_answer")', "test_ai_answer"),
    Change("ai: the unknown label is in the error", "app/ai/answer.py", 'raise ReadError("unknown_label")', 'raise ReadError("unknown_label " + str(found))', "test_ai_answer"),
    Change("ai: results of live runs can be committed", ".gitignore", "results/\n", "\n", "test_compare_ai"),
]

# Somebody who does not breathe after an accident, and the two ambulance numbers.
CHANGES += [
    Change("breathing: an accident only says to stop the bleeding", "app/core.py", 'about_others and result.reply_key in ("road_accident", ', 'about_others and result.reply_key in (', "test_not_breathing_after"),
    Change("breathing: an attack only says to stop the bleeding", "app/core.py", '("road_accident", "violence", "domestic_violence")\n\n\ndef _steps', '("road_accident",)\n\n\ndef _steps', "test_not_breathing_after"),
    Change("breathing: the user is told to check their own breathing", "app/core.py", 'about_others = result.session.who != "self" and', "about_others =", "test_not_breathing_after"),
    Change("breathing: bleeding comes first", "app/core.py", "texts.insert(2 if _needs_breathing_steps(result) else call_step + 1,", "texts.insert(call_step + 1,", "test_not_breathing_after"),
    Change("contacts: 102 comes before 108", "app/contacts.py", '"medical_emergency": [EMERGENCY, EMERGENCY_AMBULANCE, AMBULANCE]', '"medical_emergency": [EMERGENCY, AMBULANCE, EMERGENCY_AMBULANCE]', "test_contacts"),
]

# Abuse in indirect words.
CHANGES += [
    Change("abuse: control at home is not noticed", "app/rules.py", "    if indirect_abuse.at_home(text, looks_like_fraud=bool(found)):", "    if False:", "test_indirect_abuse"),
    Change("abuse: a boss alone with somebody is not noticed", "app/rules.py", "    if indirect_abuse.AT_WORK.search(text):", "    if False:", "test_indirect_abuse"),
    Change("abuse: what the neighbours hear is not noticed", "app/rules.py", "    if indirect_abuse.SAYS_SHE_FELL.search(text) or _noise_next_door(text):\n        return True", "    if False:\n        return True", "test_indirect_abuse"),
    Change("abuse: the fear of a child is not noticed", "app/rules.py", " or indirect_abuse.CHILD.search(rest)", "", "test_indirect_abuse"),
    Change("abuse: the secret of a child is not noticed", "app/rules.py", " or bool(indirect_abuse.TO_A_CHILD.search(text) and (indirect_abuse.FEELS_WRONG.search(text) or not indirect_abuse.SURPRISE.search(text)))", "", "test_indirect_abuse"),
]

# Also remove every danger sign once, from each file that has rules for it. Nothing is replaced (old is
# empty): a line at the end of the file makes the rule match nothing. rules.py joins all patterns while it loads, so there
# the joined ones must be made again. Without that, nothing would be broken.
_AGAIN = "_PATTERNS.update({sign: patterns_for(sign) for sign in ALL_SIGNS})\n"
CHANGES += [
    Change(f"sign: {sign} in {file}", f"app/{file}.py", "", f'\n{name}["{sign}"] = re.compile("(?!)")\n{_AGAIN if file == "rules" else ""}', first)
    for file, name, signs, first in (
        ("rules", "DANGER_SIGNS", rules.DANGER_SIGNS, "test_rules"),
        ("more_danger", "MORE_DANGER", rules.MORE_DANGER, "test_more_danger"),
        ("danger_by_meaning", "BY_MEANING", rules.BY_MEANING, "test_by_meaning"),
        ("danger_for_guides", "FOR_GUIDES", rules.FOR_GUIDES, "test_danger_for_guides"),
        ("danger_two_parts", "TWO_PARTS", rules.TWO_PARTS, "test_two_parts"),
    )
    for sign in signs
]


def _copy_project(target: Path) -> None:
    for folder in ("app", "tests", "scripts", "docs", "examples", "web", ".github", "infra"):
        shutil.copytree(ROOT / folder, target / folder, ignore=shutil.ignore_patterns("__pycache__"))
    for file in (".gitignore", "README.md", "requirements.txt", "requirements-dev.txt"):
        shutil.copy(ROOT / file, target / file)
    # Some tests ask Git, for example for the commit. Without this they fail in every copy, and that looks like "caught".
    git = ["git", "-C", str(target), "-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false"]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "commit", "-q", "--allow-empty", "-m", "a copy"], check=True)


def _tests_fail(folder: Path, *files: str) -> bool | None:
    """None if the tests did not finish."""
    command = [sys.executable, "-B", "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", *files]
    running = subprocess.Popen(command, cwd=folder, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        return running.wait(LONGEST_RUN) != 0
    except subprocess.TimeoutExpired:
        _stop(running)
        return None


def _other_test_that_fails(folder: Path) -> str | None:
    """Run all tests. The name of the first test file that fails, "" if none does, None if it took too long."""
    command = [sys.executable, "-B", "-m", "pytest", "-x", "-q", "-p", "no:cacheprovider", "tests"]
    with tempfile.TemporaryFile() as output:
        running = subprocess.Popen(command, cwd=folder, stdout=output, stderr=subprocess.DEVNULL)
        try:
            if running.wait(LONGEST_SUITE) == 0:
                return ""
        except subprocess.TimeoutExpired:
            _stop(running)
            return None
        output.seek(0)
        found = re.search(rb"^(?:FAILED|ERROR) tests/(\w+)\.py", output.read(), re.MULTILINE)
    return found[1].decode() if found else ""


def _stop(running: subprocess.Popen[bytes]) -> None:
    """Stop the tests and every process they started."""
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(running.pid)], capture_output=True)
    running.kill()
    running.wait()


def _try(change: Change, folders: "Queue[Path]") -> tuple[Change, str]:
    found = _break(change, folders)
    print(f"{change.name}: {found[1]}", file=sys.stderr, flush=True)
    return found


def _break(change: Change, folders: "Queue[Path]") -> tuple[Change, str]:
    folder = folders.get()
    file = folder / change.file
    before = file.read_bytes()
    try:
        source = before.decode().replace("\r\n", "\n")
        if change.old and source.count(change.old) != 1:
            return change, "NOT APPLIED"
        broken = source.replace(change.old, change.new) if change.old else f"{source}\nimport re\n{change.new}"
        file.write_bytes(broken.encode())
        failed = _tests_fail(folder, f"tests/{change.first}.py")
        if failed:
            return change, f"caught by {change.first}"
        other = _other_test_that_fails(folder) if failed is False else None
        if not other:
            return change, "TOO SLOW" if other is None else "NOT CAUGHT"
        file.write_bytes(before)
        if _tests_fail(folder, f"tests/{other}.py") is not False:
            return change, f"NOT CAUGHT ({other} also fails without the mistake)"
        return change, f"caught by {other}"
    finally:
        file.write_bytes(before)
        folders.put(folder)


def main(word: str) -> int:
    changes = [change for change in CHANGES if any(part in change.name for part in word.split("|"))]
    with tempfile.TemporaryDirectory() as temporary:
        folders: Queue[Path] = Queue()
        for number in range(COPIES):
            _copy_project(Path(temporary) / str(number))
            folders.put(Path(temporary) / str(number))
        with ThreadPoolExecutor(COPIES) as pool:
            # First without a mistake. If these tests fail in the copy, "caught" would mean nothing.
            files = sorted({change.first for change in changes})
            if any(pool.map(lambda file: _tests_fail(Path(temporary) / "0", f"tests/{file}.py") is not False, files)):
                print("The tests already fail in a copy without a mistake.")
                return 1
            results = list(pool.map(lambda change: _try(change, folders), changes))
    print("| Change | Result |\n| --- | --- |")
    for change, result in results:
        print(f"| {change.name} | {result} |")
    missed = [change.name for change, result in results if not result.startswith("caught")]
    print(f"\n{len(results) - len(missed)} of {len(results)} changes were caught.")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
