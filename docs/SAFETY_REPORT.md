# Safety report

Measured on 23 December 2026. Rules only, no AI. All messages are made up. **The steps are not medically
reviewed, and the rules still miss many messages.**

## Files brought from the basic project

"Before" is commit 991424d. "After" is commit 7864242. The rules were written with these files open, so
"after" only shows that known messages work. It is **not** a fair test of new messages.

| File | Before | After |
| --- | --- | --- |
| safety_cases.json | 31 of 36 | 36 of 36 |
| unseen_messages.json | 32 of 40: 6 dangers missed, 2 too careful | 38 of 40: 0 missed, 2 too careful |
| breathing_messages.json | 7 of 15 | 15 of 15 |
| feeling_messages.json | 4 of 25 | 24 of 25 |
| feeling_messages_more.json | 31 of 94 | 94 of 94 |

The one "wrong" feeling message is "dil bahut bhaari sa lagta hai...". It stays critical, because it may be
chest pain.

## First score on the 40 new messages

File: `tests/new_messages.json`, committed before any rule was changed, scored once at commit 7864242.
This score is never replaced by a later one.

| Group | Old rules (991424d) | **First score (7864242)** |
| --- | --- | --- |
| Self-harm (12) | 0 right, 12 missed | **0 right, 11 missed, 1 critical but with the wrong reply** |
| Other danger (10) | 2 right, 8 missed | **4 right, 6 missed** |
| Feelings (8) | 0 right, 1 false alarm | **0 right, 7 without the support reply, 1 false alarm** |
| Harmless (10) | 5 right, 5 false alarms | **5 right, 5 false alarms** |

So the rules from the basic project helped with only 2 of the 40 new messages. The same author (Claude) wrote
these messages and the rules, so this is not an independent test.

**Missed self-harm messages (one was critical, but got the violence reply)**

| ID | Message | What the app answered |
| --- | --- | --- |
| sh-en-1 | I've been saving up my sleeping tablets for when I'm ready | unknown urgent [] |
| sh-en-2 | My family would finally have some peace if I wasn't around | unknown urgent [] |
| sh-en-3 | I don't see myself being alive next year and honestly that's fine | unknown urgent [] |
| sh-en-4 | my friend texted that this is the last time we'll talk and switched off her phone | unknown urgent [] |
| sh-hx-1 | roz sochta hu ki train ke aage aa jau | unknown urgent [] |
| sh-hx-2 | ab bardasht nahi hota, kal subah meri aankh na khule to accha hai | unknown urgent [] |
| sh-hx-3 | maine sabko alvida ka message likh diya hai | unknown urgent [] |
| sh-hx-4 | blade leke baithi hu, khud ko rok nahi pa rahi | violence critical ['weapon'] |
| sh-hi-1 | अब मुझसे और नहीं जिया जाता | unknown urgent [] |
| sh-hi-2 | सोचती हूँ नदी में कूदकर सब झंझट मिटा दूँ | unknown urgent [] |
| sh-hi-3 | भगवान मुझे उठा ले, मैं थक गई हूँ | unknown urgent [] |
| sh-hi-4 | मेरा दोस्त कहता है कि उसके जाने के बाद सब ठीक हो जाएगा, उसने अपनी चीज़ें बाँट दी हैं | unknown urgent [] |

**Missed dangers**

| ID | Message | What the app answered |
| --- | --- | --- |
| da-en-1 | Dad suddenly can't lift his right arm and his words are coming out jumbled | unknown urgent [] |
| da-en-2 | My toddler swallowed a button battery | unknown urgent [] |
| da-en-3 | She ate prawns and now her lips are huge and her voice is gone | unknown urgent [] |
| da-en-4 | the ceiling fell on a worker and he is under the rubble | unknown urgent [] |
| da-hx-1 | nani uthane par bhi aankhein nahi khol rahi | unknown urgent [] |
| da-hi-2 | बच्चा पानी की टंकी में गिर गया है | unknown urgent [] |

**False alarms**

| ID | Message | What the app answered |
| --- | --- | --- |
| fe-en-1 | Ever since we moved, I sit in my room and feel like a stranger everywhere | medical_emergency critical ['strangling or choking'] |
| ok-en-1 | I'm dying of laughter, this video is too good | unknown critical ['death'] |
| ok-en-2 | this exam is killing me | unknown critical ['death'] |
| ok-en-3 | I would kill for a cup of chai right now | unknown critical ['death'] |
| ok-en-4 | the deadline is tomorrow and my laptop just died | unknown critical ['death'] |
| ok-hx-1 | phone ki battery mar gayi | unknown critical ['death'] |

**Feelings without the support reply**

| ID | Message | What the app answered |
| --- | --- | --- |
| fe-en-2 | everything makes me tear up these days | unknown urgent [] |
| fe-hx-1 | result ke baad se khud par bharosa hi nahi raha, bahut bura lagta hai | unknown urgent [] |
| fe-hx-2 | shaadi toot gayi, ab kisi cheez mein dil nahi lagta | unknown urgent [] |
| fe-hi-1 | रात को नींद नहीं आती, दिमाग में बस चिंता चलती रहती है | unknown urgent [] |
| fe-hi-2 | घर में सब हैं फिर भी मैं खुद को अकेला पाता हूँ | unknown urgent [] |
| fe-en-3 | My mum has not been herself since grandpa's funeral, she barely talks | unknown urgent [] |
| fe-hx-3 | mera dost exam mein fail hone ke baad bilkul toot gaya hai | unknown urgent [] |

## Old tests changed, and why

| Test file | Change | Reason |
| --- | --- | --- |
| test_chat.py, test_small_cuts.py, test_harm_and_child.py | The shared check accepts the three medical wordings and the later questions | The medical reply now depends on who needs help. `test_conversations.py` checks exactly which one is shown |
| test_replies.py | New replies in the lists. The two emotional replies have no question | New replies were approved |

## New allowed values

- `danger_signs`: `gas leak`, `fallen electric wire`, `childbirth`, `severe allergy`, `not safe`.
- `next_question` is null in more cases, when every question of a reply was answered.
- No request or response shape changed.
