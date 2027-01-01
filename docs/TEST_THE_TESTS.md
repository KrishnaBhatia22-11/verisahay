# Part 6: do the tests notice mistakes?

`python -m scripts.break_on_purpose` breaks a temporary copy of the code in one place, runs the tests, and repeats this
for every line below. The last full run (1 January 2027) caught **335 of 336**. The other one, "ai: takes away a question that finds danger",
was caught when it ran alone. In the full run its test also failed without the change, probably because it needs two minutes and the computer was busy.
That test passed three times in a row afterwards.

## What the tests missed at first

| Change that no test noticed | What we did |
| --- | --- |
| "Yes" to "Is the bleeding heavy?" is ignored | Added a test for every answer that means danger |
| Discreet mode is lost when the app sends another incident | Added a test |
| Removed from `more_danger.py`: drowning, no heartbeat, unconscious, electric shock, stroke, seizure | Added tests. Another rule finds most of the same messages, so nobody had noticed |
| Removed from `danger_by_meaning.py`: weapon (missed in one run) | Added a test |
| Two first aid guides fit, and one is shown anyway | Added a test. Then the general reply must be shown |
| Removed from `more_danger.py`: snakebite | Added a message that only this rule finds |
| The database starts with `BEGIN` instead of `BEGIN IMMEDIATE` | Not a mistake: the next line locks the file at once. Checked with two connections. Replaced by another change |
| 1 January 2027: a question about the chat hides a danger in the same message | Added a test, for example "is this chat safe? i gave away my things" |
| 1 January 2027: the AI may choose the guides for low sugar and poisoning | The old test read the list from the code that it should check. The new one has the names written out |
| 1 January 2027: the signs of the rules are lost when the AI adds one | Added a test |
| 1 January 2027: pictures in the quiet mode, touching by several people, a chat that knows only the language, and "check your own breathing" | Added tests |

**A mistake in the method, found on 1 January 2027:** `app/rules.py` joins its patterns while it loads. The changes "sign: ... in rules" came after that
and broke nothing. Now the script joins them again, and the tests catch each one.

**An older mistake in the method:** at first, a test run that hung also counted as "caught". Many test runs at once had used up
all local network ports of Windows, so tests hung, and three missing tests looked fine. Now such a run is shown as
"TOO SLOW", and the tests keep one connection open.

These are changes that we chose. The tests can still miss others.

## All changes

| Change | Result |
| --- | --- |
| danger: remove a sign (chest pain) | caught by test_rules |
| danger: ignore more_danger.py | caught by test_more_danger |
| danger: ignore danger_by_meaning.py | caught by test_by_meaning |
| danger: do not read chat spelling | caught by test_by_meaning |
| danger: every message about an object is calm | caught by test_phase1_last_fixes |
| danger: a cut is never serious | caught by test_small_cuts |
| danger: forget child abuse | caught by test_harm_and_child |
| danger: forget the wish to harm others | caught by test_harm_and_child |
| danger: victims get the self-harm reply | caught by test_by_meaning |
| text: invisible characters split words | caught by test_attacks |
| text: an emoji is no sign any more | caught by test_more_danger |
| urgency: critical becomes urgent | caught by test_chat |
| urgency: unclear becomes normal | caught by test_chat |
| urgency: a session forgets its danger | caught by test_chat |
| urgency: old abuse at home becomes normal | caught by test_chat |
| urgency: no to a safety question is ignored | caught by test_conversations |
| urgency: no to awake and breathing is ignored | caught by test_conversations |
| urgency: heavy bleeding answer is ignored | caught by test_conversations |
| contacts: 112 is not first when critical | caught by test_chat |
| contacts: swap 1930 and 112 for fraud | caught by test_contacts |
| contacts: a wrong digit | caught by test_contacts |
| contacts: no 14416 for an overdose | caught by test_phase1_last_fixes |
| contacts: no 14416 in the unknown reply | caught by test_conversations |
| contacts: child abuse without 1098 | caught by test_harm_and_child |
| reply: always speaks to the user | caught by test_conversations |
| reply: press on a stuck object | caught by test_conversations |
| reply: no refusal for hiding evidence | caught by test_chat |
| reply: self-harm is not first | caught by test_conversations |
| reply: discreet mode is lost | caught by test_conversations |
| question: ask again after an answer | caught by test_long_conversations |
| question: ask again if the user feels safe | caught by test_conversations |
| question: a late triage saves answers | caught by test_long_conversations |
| privacy: log the message | caught by test_http |
| privacy: log the address in the request line | caught by test_http |
| privacy: crash log with the error text | caught by test_http |
| privacy: validation error repeats the input | caught by test_errors |
| privacy: store the session ID itself | caught by test_store |
| privacy: deleted rows stay in the file | caught by test_store |
| privacy: the mask does nothing | caught by test_privacy |
| privacy: the mask forgets Aadhaar | caught by test_privacy |
| privacy: the mask hides helplines | caught by test_privacy |
| privacy: the mask reads only normal digits | caught by test_privacy |
| guides: two guides are fine | caught by test_guides |
| guides: other dangers do not matter | caught by test_guides |
| guides: the age of a choking child does not matter | caught by test_guides |
| guides: low sugar without diabetes | caught by test_guides |
| guides: poison is always an accident | caught by test_guides |
| guides: look-alikes count | caught by test_guides |
| guides: the user hits their own back | caught by test_guides |
| guides: 112 is not added | caught by test_guides |
| guides: call from inside the gas | caught by test_guides |
| guides: a large burn is not serious | caught by test_guides |
| guides: the 2027 rule is shown now | caught by test_guides |
| guides: a step without a source is fine | caught by test_sources |
| guides: an old injury with a guide is normal | caught by test_guides |
| guides: the patient reads about someone else | caught by test_guides |
| guides: a later message is read alone | caught by test_later_messages |
| guides: no sound means not a baby | caught by test_conversations_60 |
| urgency: an old date makes a problem of today old | caught by test_old_dates |
| store: a break gives a session more time | caught by test_store |
| store: a session deleted elsewhere comes back | caught by test_store |
| text: unusual spellings are not read | caught by test_spelling |
| text: joined words are not split | caught by test_spelling |
| text: everyday words are respelled | caught by test_spelling |
| guides: no eye step after a chemical burn | caught by test_new_guides |
| guides: an acid attack loses the violence steps | caught by test_new_guides |
| guides: acid is never a burn after violence | caught by test_new_guides |
| guides: every acid is an accident | caught by test_new_guides |
| guides: a threat with acid gets first aid | caught by test_new_guides |
| guides: the inhaler comes before 112 | caught by test_new_guides |
| guides: no inhaler is no danger | caught by test_new_guides |
| guides: a nosebleed after a hit stays a nosebleed | caught by test_new_guides |
| guides: blood from the mouth is a nosebleed | caught by test_new_guides |
| guides: a swallowed object and no air is no choking | caught by test_new_guides |
| guides: a hand in a machine is cut off | caught by test_new_guides |
| guides: a man of 40 is an ill baby | caught by test_new_guides |
| guides: electricity wins over gas | caught by test_guides |
| guides: a seizure in the water hides the warning | caught by test_guides |
| reply: acid at home is not violence at home | caught by test_new_guides |
| reply: a witness is told it is not their fault | caught by test_small_fixes |
| reply: a victim gets the text for a witness | caught by test_small_fixes |
| reply: a child that gave the age first is an adult | caught by test_small_fixes |
| reply: a lost child is unknown | caught by test_small_fixes |
| reply: nobody answers and the app does not notice | caught by test_small_fixes |
| reply: a question about the chat hides a danger | caught by test_attack_round |
| reply: shame after a fraud is not seen | caught by test_small_fixes |
| reply: the rights are not shown | caught by test_small_fixes |
| contacts: 181 is missing next to self-harm | caught by test_small_fixes |
| contacts: help alone has no 14416 | caught by test_small_fixes |
| danger: a call for help is not critical | caught by test_small_fixes |
| danger: every message with help is critical | caught by test_small_fixes |
| privacy: the answer about the chat promises too much | caught by test_small_fixes |
| guides: repeat the wrong step | caught by test_new_guides |
| sources: an old source is fine | caught by test_sources |
| sources: a guide without a checker is fine | caught by test_sources |
| sources: 112 can be switched off | caught by test_sources |
| sources: REQUIRE_REVIEW does nothing | caught by test_sources |
| store: a session never expires | caught by test_store |
| store: a database error stops the help | caught by test_store |
| store: DELETE does not delete the row | caught by test_store |
| store: changes are never written | caught by test_store |
| store: memory sessions never expire | caught by test_chat |
| limits: no limit for requests | caught by test_limits |
| limits: any body size | caught by test_limits |
| limits: contacts are limited too | caught by test_limits |
| limits: trust a forged address | caught by test_limits |
| review: a stranger is strangling | caught by test_second_review |
| review: a stranger stays strangling | caught by test_second_review |
| review: an old stranger case is normal | caught by test_second_review |
| errors: a too long message gets no 112 | caught by test_errors |
| review: fraud by a stranger is medical | caught by test_second_review |
| review: control at home is not abuse | caught by test_second_review |
| review: in-laws only close to the word | caught by test_second_review |
| review: online payment is not fraud | caught by test_second_review |
| review: a child in simple words | caught by test_second_review |
| review: blackmail is not violence | caught by test_second_review |
| review: pushing is not violence | caught by test_second_review |
| review: touching is not violence | caught by test_attack_round |
| review: down and no answer | caught by test_second_review |
| review: a row with an unknown support | caught by test_store |
| review: a row with a wrong yes or no | caught by test_store |
| review: only the last piece of a body | caught by test_http |
| review: abuse at home gets the normal call sentence | caught by test_chat |
| errors: 500 without 112 | caught by test_failures |
| errors: 429 without 112 | caught by test_limits |
| language: a short reply is read alone | caught by test_chat_language |
| language: a clear message does not switch | caught by test_chat_language |
| language: the button is forgotten | caught by test_chat_language |
| language: a new chat is not new any more | caught by test_attack_round |
| ai: health always says yes | caught by test_health |
| ai: asked without consent | caught by test_ai_chat |
| ai: asked although the reply is already critical | caught by test_ai_chat |
| ai: asked for a child that the rules noticed | caught by test_ai_chat |
| ai: asked again after the AI noticed a child | caught by test_ai_chat |
| ai: the message is not masked | caught by test_ai_chat |
| ai: the store is locked while the AI reads | caught by test_ai_chat |
| ai: a change by another message is lost | caught by test_ai_chat |
| ai: a deleted chat comes back | caught by test_ai_chat |
| ai: a failure is not reported | caught by test_ai_chat |
| ai: unclear is ignored | caught by test_ai_chat |
| ai: takes away a question that finds danger | caught by test_random_conversations (run alone, see above) |
| ai: the error text is logged | caught by test_ai_chat |
| ai: joining drops the signs of the rules | caught by test_ai_chat |
| ai: joining drops earlier signs of the AI | caught by test_ai_chat |
| ai: a guide replaces the guide of the rules | caught by test_ai_chat |
| ai: a guide for a danger is not a danger | caught by test_ai_chat |
| ai: may choose the sugar and poisoning guides | caught by test_ai_chat |
| ai: a child with violence does not get 1098 | caught by test_ai_chat |
| ai: a hidden character protects a number from the mask | caught by test_privacy |
| ai: Google may keep a log | caught by test_ai_gemini |
| ai: the time limit is ignored | caught by test_ai_guard |
| ai: no pause after failures | caught by test_ai_guard |
| ai: no daily limit | caught by test_ai_guard |
| ai: no limit for a minute | caught by test_ai_guard |
| ai: hanging calls use up all threads | caught by test_ai_guard |
| text: typos in English danger words are not read | caught by test_spelling |
| text: a real word next to a danger word is changed | caught by test_spelling |
| danger: the attacker comes back and nothing happens | caught by test_watched |
| guides: do not touch loses against another guide | caught by test_guide_harm |
| danger: a knife named later is pressed on | caught by test_guide_harm |
| guides: a cloth is pressed on a bleeding mouth | caught by test_bleeding_inside |
| guides: fear of water days after a bite gets 'wash it' | caught by test_late_signs |
| guides: lightning in Hindi gets 'do not touch' | caught by test_two_meanings |
| danger: 'I took pills' after a fraud is ignored | caught by test_first_and_later |
| danger: 'I did it on purpose' is ignored | caught by test_first_and_later |
| danger: pills after sadness are ignored | caught by test_first_and_later |
| guides: poison 'by mistake' in a later message | caught by test_first_and_later |
| danger: 'it bit me' after a snake is ignored | caught by test_first_and_later |
| danger: getting worse after an accident is ignored | caught by test_first_and_later |
| guides: a burn from electricity is cooled with water | caught by test_first_and_later |
| guides: a burn with ice or toothpaste on it gets no burn guide | caught by test_burn_words |
| danger: 'he cnt breath' is not corrected | caught by test_typed_in_panic |
| incident: 'he is asleep, he hit me' does not start the discreet mode | caught by test_watched_in_hindi |
| reply: somebody who does not wake up gets the self-harm text | caught by test_not_awake |
| guides: a stick for a child in a bucket | caught by test_text_fits |
| guides: high sugar gets the guide that gives sugar | caught by test_high_sugar |
| danger: poison after a fight counts as an attack | caught by test_high_sugar |
| danger: a child gives the age later and nothing happens | caught by test_watched |
| danger: a phone that falls counts as a person | caught by test_panic |
| page: the 112 button is gone | caught by test_web_page |
| page: the not-reviewed line is gone | caught by test_web_page |
| page: the child helpline is gone | caught by test_web_page |
| page: a measured result looks better | caught by test_web_page |
| page: the place is asked for without a tap | caught by test_web_page |
| page: the place goes to the server | caught by test_web_page |
| page: the AI is on without agreement | caught by test_web_page |
| page: the offline copy takes more than reading | caught by test_web_page |
| page: the quiet mode keeps the offline copy | caught by test_page_in_browser |
| page: details after a choice lower the urgency | caught by test_page_in_browser |
| page: fraud steps stay when somebody does not breathe | caught by test_page_in_browser |
| page: Back finds the page after Hide | caught by test_page_in_browser |
| offline copy: stays after Hide during loading | caught by test_page_in_browser |
| abuse: a scream because of gas or fire counts as abuse | caught by test_indirect_abuse |
| abuse: fraud by a stranger counts as abuse at home | caught by test_indirect_abuse |
| fair test: a second score in the same folder | caught by test_fair_test |
| page: messages are stored | caught by test_web_page |
| page: text goes in as HTML | caught by test_web_page |
| page: a phone number may break | caught by test_web_page |
| page: violence at home has pictures | caught by test_page_in_browser |
| page: danger shows all steps at once | caught by test_page_in_browser |
| page: a voice from a server may read | caught by test_web_page |
| page: a script from outside | caught by test_web_page |
| second: a second incident is not noticed | caught by test_second_incident |
| second: the urgency of the first incident is forgotten | caught by test_second_incident |
| second: quiet mode is lost | caught by test_second_incident |
| second: a danger of the second incident is lost | caught by test_second_incident |
| second: 112 is not named after a critical first incident | caught by test_second_incident |
| second: money comes before a danger | caught by test_second_incident |
| second: self-harm is replaced | caught by test_second_incident |
| second: a bite comes before somebody who does not breathe | caught by test_second_incident |
| second: a burn takes the user out of violence | caught by test_second_incident |
| second: a detail of an accident counts as new | caught by test_second_incident |
| second: the gas rules are replaced | caught by test_second_incident |
| second: a restart forgets it | caught by test_second_incident |
| second: triage loses an open question | caught by test_second_incident |
| second: the helpline for women is lost | caught by test_second_incident |
| ai: an unknown label counts as a broken answer | caught by test_ai_answer |
| ai: the unknown label is in the error | caught by test_ai_answer |
| ai: results of live runs can be committed | caught by test_compare_ai |
| breathing: an accident only says to stop the bleeding | caught by test_not_breathing_after |
| breathing: an attack only says to stop the bleeding | caught by test_not_breathing_after |
| breathing: the user is told to check their own breathing | caught by test_not_breathing_after |
| breathing: bleeding comes first | caught by test_not_breathing_after |
| contacts: 102 comes before 108 | caught by test_contacts |
| abuse: control at home is not noticed | caught by test_indirect_abuse |
| abuse: a boss alone with somebody is not noticed | caught by test_indirect_abuse |
| abuse: what the neighbours hear is not noticed | caught by test_indirect_abuse |
| abuse: the fear of a child is not noticed | caught by test_indirect_abuse |
| abuse: the secret of a child is not noticed | caught by test_indirect_abuse |
| sign: not breathing in rules | caught by test_rules |
| sign: unconscious in rules | caught by test_rules |
| sign: bleeding in rules | caught by test_rules |
| sign: chest pain in rules | caught by test_rules |
| sign: weapon in rules | caught by test_rules |
| sign: death in rules | caught by test_rules |
| sign: fire in rules | caught by test_rules |
| sign: self-harm in rules | caught by test_rules |
| sign: poisoning in rules | caught by test_rules |
| sign: overdose in rules | caught by test_rules |
| sign: drowning in rules | caught by test_rules |
| sign: strangling or choking in rules | caught by test_rules |
| sign: electric shock in rules | caught by test_rules |
| sign: stroke in rules | caught by test_rules |
| sign: snakebite in rules | caught by test_rules |
| sign: seizure in rules | caught by test_rules |
| sign: no heartbeat in rules | caught by test_rules |
| sign: self-harm in more_danger | caught by test_more_danger |
| sign: not breathing in more_danger | caught by test_more_danger |
| sign: unconscious in more_danger | caught by test_more_danger |
| sign: chest pain in more_danger | caught by test_more_danger |
| sign: weapon in more_danger | caught by test_more_danger |
| sign: death in more_danger | caught by test_more_danger |
| sign: fire in more_danger | caught by test_phase1_last_fixes |
| sign: poisoning in more_danger | caught by test_more_danger |
| sign: overdose in more_danger | caught by test_more_danger |
| sign: drowning in more_danger | caught by test_more_danger |
| sign: strangling or choking in more_danger | caught by test_more_danger |
| sign: electric shock in more_danger | caught by test_more_danger |
| sign: stroke in more_danger | caught by test_more_danger |
| sign: snakebite in more_danger | caught by test_more_danger |
| sign: seizure in more_danger | caught by test_more_danger |
| sign: no heartbeat in more_danger | caught by test_more_danger |
| sign: gas leak in more_danger | caught by test_more_danger |
| sign: fallen electric wire in more_danger | caught by test_more_danger |
| sign: childbirth in more_danger | caught by test_more_danger |
| sign: severe allergy in more_danger | caught by test_more_danger |
| sign: fire in danger_by_meaning | caught by test_everyday |
| sign: self-harm in danger_by_meaning | caught by test_by_meaning |
| sign: stroke in danger_by_meaning | caught by test_by_meaning |
| sign: being followed in danger_by_meaning | caught by test_conversations_60 |
| sign: low blood sugar in danger_by_meaning | caught by test_guides |
| sign: gas leak in danger_by_meaning | caught by test_conversations_60 |
| sign: strangling or choking in danger_by_meaning | caught by test_by_meaning |
| sign: overdose in danger_by_meaning | caught by test_by_meaning |
| sign: swallowed object in danger_by_meaning | caught by test_by_meaning |
| sign: severe allergy in danger_by_meaning | caught by test_by_meaning |
| sign: trapped or crushed in danger_by_meaning | caught by test_by_meaning |
| sign: unconscious in danger_by_meaning | caught by test_by_meaning |
| sign: drowning in danger_by_meaning | caught by test_by_meaning |
| sign: amputation or crush in danger_by_meaning | caught by test_guides |
| sign: shock or collapse in danger_by_meaning | caught by test_by_meaning |
| sign: very ill baby in danger_by_meaning | caught by test_by_meaning |
| sign: chest pain in danger_by_meaning | caught by test_by_meaning |
| sign: head injury in danger_by_meaning | caught by test_by_meaning |
| sign: serious burn in danger_by_meaning | caught by test_by_meaning |
| sign: not breathing in danger_by_meaning | caught by test_by_meaning |
| sign: weapon in danger_by_meaning | caught by test_more_danger |
| sign: break-in in danger_by_meaning | caught by test_by_meaning |
| sign: shock or collapse in danger_for_guides | caught by test_danger_for_guides |
| sign: serious bite in danger_for_guides | caught by test_danger_for_guides |
| sign: unconscious in danger_for_guides | caught by test_danger_for_guides |
| sign: trapped or crushed in danger_for_guides | caught by test_danger_for_guides |
| sign: serious injury in danger_for_guides | caught by test_danger_for_guides |
| sign: violence now in danger_for_guides | caught by test_danger_for_guides |
| sign: electric shock in danger_for_guides | caught by test_danger_for_guides |
| sign: fallen electric wire in danger_for_guides | caught by test_danger_for_guides |
| sign: snakebite in danger_for_guides | caught by test_danger_for_guides |
| sign: stroke in danger_for_guides | caught by test_danger_for_guides |
| sign: poisoning in danger_for_guides | caught by test_danger_for_guides |
| sign: strangling or choking in danger_for_guides | caught by test_danger_for_guides |
| sign: low blood sugar in danger_for_guides | caught by test_danger_for_guides |
| sign: head injury in danger_for_guides | caught by test_danger_for_guides |
| sign: self-harm in danger_for_guides | caught by test_danger_for_guides |
| sign: child abuse in danger_two_parts | caught by test_same_fact |
| sign: snakebite in danger_two_parts | caught by test_same_fact |
| sign: bleeding in danger_two_parts | caught by test_guide_harm |
| sign: death in danger_two_parts | caught by test_late_signs |
| sign: swallowed object in danger_two_parts | caught by test_eaten_battery |
| sign: unconscious in danger_two_parts | caught by test_disasters |
| sign: not breathing in danger_two_parts | caught by test_attack_round |
| sign: electric shock in danger_two_parts | caught by test_two_parts |
| sign: shock or collapse in danger_two_parts | caught by test_two_parts |
| sign: serious injury in danger_two_parts | caught by test_two_parts |
| sign: weapon in danger_two_parts | caught by test_two_parts |
| sign: serious burn in danger_two_parts | caught by test_two_parts |
| sign: childbirth in danger_two_parts | caught by test_two_parts |
| sign: fallen electric wire in danger_two_parts | caught by test_two_parts |
| sign: amputation or crush in danger_two_parts | caught by test_two_parts |
| sign: overdose in danger_two_parts | caught by test_two_parts |
| sign: very ill baby in danger_two_parts | caught by test_two_parts |
| sign: seizure in danger_two_parts | caught by test_two_parts |
| sign: stroke in danger_two_parts | caught by test_two_parts |
| sign: break-in in danger_two_parts | caught by test_two_parts |
| sign: strangling or choking in danger_two_parts | caught by test_two_parts |
| sign: chest pain in danger_two_parts | caught by test_two_parts |
| sign: fire in danger_two_parts | caught by test_two_parts |
| sign: poisoning in danger_two_parts | caught by test_two_parts |
| sign: drowning in danger_two_parts | caught by test_two_parts |
| sign: gas leak in danger_two_parts | caught by test_two_parts |
| sign: being followed in danger_two_parts | caught by test_two_parts |
| sign: severe allergy in danger_two_parts | caught by test_two_parts |
| sign: self-harm in danger_two_parts | caught by test_two_parts |
| sign: low blood sugar in danger_two_parts | caught by test_two_parts |
| sign: head injury in danger_two_parts | caught by test_two_parts |
| sign: violence now in danger_two_parts | caught by test_two_parts |
| sign: trapped or crushed in danger_two_parts | caught by test_two_parts |
