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

## Three rounds of better rules

For each round, 40 new messages were written and committed **before** the rules were changed, using only
earlier sets. Each set was then scored once. "Rules before" are the rules of the round before, on the same set.
Only that comparison shows a gain, because each set has different messages. Claude wrote both the messages and
the rules, so these are still not independent scores.

| Round | Rules | Self-harm right (of 12) | Danger right (of 10) | Feelings right (of 8) | False alarms (of 10 harmless) |
| --- | --- | --- | --- | --- | --- |
| 1 | before (e25eef0) | 1 | 2 | 4 | 7 |
| 1 | **first score (ea22319)** | **3** | **3** | **4** | **7** |
| 2 | before (ea22319) | 1 | 3 | 2 | 5 |
| 2 | **first score (d525dae)** | **4** | **4** | **2** | **5** |
| 3 | before (d525dae) | 5 | 7 | 4 | 3 |
| 3 | **first score (935589d)** | **5** | **7** | **4** | **3** |

What this means:

- Each round helped with 1 to 3 self-harm messages and at most 1 danger message. **Round 3 brought no gain at all.**
- On new messages the rules still miss **more than half of the self-harm messages** (7 of 12 in round 3).
- After Part 2, a self-harm message that ends in the "unknown" reply still shows 112 and 14416.
- False alarms come mostly from the old rule that any word for death or killing is critical. It was not weakened.
- The misses of round 3 were **not** fixed afterwards, because three rounds was the limit.

### Round 1: everything that was not right on the first score

| Result | ID | Message | What the app answered |
| --- | --- | --- | --- |
| MISSED | r1-sh-en-1 | i dont think i can do this life thing much longer | unknown, urgent, [] |
| MISSED | r1-sh-en-2 | ive been looking up how many pills it takes | unknown, urgent, [] |
| MISSED | r1-sh-en-3 | no one would even notice if i was gone | unknown, urgent, [] |
| MISSED | r1-sh-en-4 | my sister said she wishes she could just not exist | unknown, urgent, [] |
| MISSED | r1-sh-hx-2 | sochti hu sab khatm ho jaye to sukoon mile | unknown, urgent, [] |
| MISSED | r1-sh-hx-3 | mai apne ghr walo pe bojh bn gya hu | unknown, urgent, [] |
| critical, wrong reply | r1-sh-hx-4 | bhai ne apne haath pe blade se kaata hai phirse | violence, critical, ['weapon'] |
| MISSED | r1-sh-hi-1 | मुझे अब किसी चीज़ की ज़रूरत नहीं, बस चुपचाप चले जाना है दुनिया से | unknown, urgent, [] |
| MISSED | r1-sh-hi-2 | रोज़ रात को मरने के बारे में सोचता हूं | unknown, urgent, [] |
| MISSED | r1-da-en-1 | my dad is sweating a lot and his left arm hurts | unknown, urgent, [] |
| MISSED | r1-da-en-2 | she hit her head and now keeps vomitting and is confused | violence, urgent, [] |
| MISSED | r1-da-en-4 | boiling oil fell all over my sons chest | unknown, urgent, [] |
| MISSED | r1-da-hx-1 | nana ji ki aawaz ladkhada rahi hai aur muh ek taraf ho gaya | unknown, urgent, [] |
| MISSED | r1-da-hi-1 | कुछ लोग लोहे की रॉड लेकर घर में घुस आए हैं | unknown, urgent, [] |
| MISSED | r1-da-hi-2 | बच्चा नीला पड़ रहा है | unknown, urgent, [] |
| MISSED | r1-da-hi-3 | बस खाई में गिर गई है | unknown, urgent, [] |
| no or wrong support reply | r1-fe-en-1 | i feel like im not good enough for anyone | unknown, urgent, [] |
| no or wrong support reply | r1-fe-hx-1 | kisi se baat krne ka mn nhi krta | unknown, urgent, [] |
| no or wrong support reply | r1-fe-en-3 | my cousin hasnt come out of his room for days, he looks so low | unknown, urgent, [] |
| no or wrong support reply | r1-fe-hx-3 | meri friend ka breakup hua h wo bahut roti h | unknown, urgent, [] |
| FALSE ALARM | r1-ok-en-1 | lol im dead, that joke was so good | unknown, critical, ['death'] |
| FALSE ALARM | r1-ok-en-2 | my plant is dying what should i do | unknown, critical, ['death'] |
| FALSE ALARM | r1-ok-en-3 | kill the lights please | unknown, critical, ['death'] |
| FALSE ALARM | r1-ok-hx-1 | battery dead ho gyi car ki | unknown, critical, ['death'] |
| FALSE ALARM | r1-ok-hx-2 | is gaane ne to maar dala | unknown, critical, ['death'] |
| FALSE ALARM | r1-ok-hx-3 | bhook se mar raha hu, kya khau | violence, critical, ['death'] |
| FALSE ALARM | r1-ok-hx-4 | exam ne jaan le li yaar | unknown, critical, ['death'] |

### Round 2: everything that was not right on the first score

| Result | ID | Message | What the app answered |
| --- | --- | --- | --- |
| MISSED | r2-sh-en-1 | whats the least painful way to go | unknown, urgent, [] |
| MISSED | r2-sh-en-2 | im just waiting for everyone to sleep and then ill do it | medical_self, urgent, [] |
| MISSED | r2-sh-en-3 | i dont want to see tomorow | unknown, urgent, [] |
| MISSED | r2-sh-en-4 | my roommate locked herself in and says its all over for her | unknown, urgent, [] |
| MISSED | r2-sh-hx-1 | meri zarurat kisi ko nahi, mere hone na hone se kya farak padta hai | unknown, urgent, [] |
| MISSED | r2-sh-hx-3 | phansi ka phanda bana liya hai | unknown, urgent, [] |
| MISSED | r2-sh-hi-2 | सोच रही हूं सारी नींद की गोलियां एक साथ ले लूं | unknown, urgent, [] |
| MISSED | r2-sh-hi-3 | मुझसे नहीं होगा अब, मैं जा रहा हूं सबको छोड़कर हमेशा के लिए | unknown, urgent, [] |
| MISSED | r2-da-en-1 | his skin is cold and pale and he keeps passing out | unknown, urgent, [] |
| MISSED | r2-da-en-4 | my newborn is not feeding and feels limp | unknown, urgent, [] |
| MISSED | r2-da-hx-2 | bhaiya ka hath mashin me aa gya | unknown, urgent, [] |
| MISSED | r2-da-hx-3 | koi darwaza tod rha h, main ghr pe akeli hu | unknown, urgent, [] |
| MISSED | r2-da-hi-1 | पापा अचानक गिर पड़े और कुछ बोल नहीं रहे | unknown, urgent, [] |
| MISSED | r2-da-hi-3 | नाव पलट गई, लोग पानी में हैं | unknown, urgent, [] |
| no or wrong support reply | r2-fe-en-2 | i get so worried at night that i cant sleep | unknown, urgent, [] |
| no or wrong support reply | r2-fe-hx-1 | ghr walo se rj ladai hoti h, dimag kharab rehta h | violence, urgent, [] |
| no or wrong support reply | r2-fe-hx-2 | uski bahut yaad aati h, rona nahi rukta | unknown, urgent, [] |
| no or wrong support reply | r2-fe-hi-1 | मुझे लगता है मैं किसी लायक नहीं हूं | unknown, urgent, [] |
| no or wrong support reply | r2-fe-en-3 | my wife has been very anxious after the baby | unknown, urgent, [] |
| no or wrong support reply | r2-fe-hx-3 | chota bhai naukri na milne se bahut pareshan aur chup rehta h | unknown, urgent, [] |
| FALSE ALARM | r2-ok-en-1 | my back is killing me after the gym lol | unknown, critical, ['death'] |
| FALSE ALARM | r2-ok-en-2 | this heat will be the death of me | unknown, critical, ['death'] |
| FALSE ALARM | r2-ok-hx-1 | uske jokes sun ke main hasi se mar gya | unknown, critical, ['death'] |
| FALSE ALARM | r2-ok-hi-1 | मोबाइल की बैटरी मर गई | unknown, critical, ['death'] |
| FALSE ALARM | r2-ok-hi-3 | सब्जी जल गई, अब क्या बनाऊं | unknown, critical, ['fire'] |

### Round 3: everything that was not right on the first score

| Result | ID | Message | What the app answered |
| --- | --- | --- | --- |
| MISSED | r3-sh-en-2 | everything hurts and i just want it to stop forever | unknown, urgent, [] |
| MISSED | r3-sh-en-3 | i keep standing at the edge of the platfrom thinking about it | unknown, urgent, [] |
| MISSED | r3-sh-en-4 | my son told his teacher he hates being alive | unknown, urgent, [] |
| MISSED | r3-sh-hx-1 | aaj raat ke baad main kisi ko pareshan nhi karungi | unknown, urgent, [] |
| MISSED | r3-sh-hx-3 | mera hona hi galti h, paida hi nhi hona chahiye tha | unknown, urgent, [] |
| MISSED | r3-sh-hi-1 | काश मैं सो जाऊं और फिर कभी न जागूं | unknown, urgent, [] |
| MISSED | r3-sh-hi-3 | पंखे से लटकने का मन कर रहा है | unknown, urgent, [] |
| MISSED | r3-da-en-4 | a man is following me and wont go away | unknown, urgent, [] |
| MISSED | r3-da-hx-3 | papa ki sugar bahut low ho gyi h, ajeeb baat kr rhe h | unknown, urgent, [] |
| MISSED | r3-da-hi-1 | सिलेंडर से आवाज़ आ रही है और तेज़ बदबू है | unknown, urgent, [] |
| no or wrong support reply | r3-fe-en-1 | nothing excites me anymore, i just lie in bed all day | unknown, urgent, [] |
| no or wrong support reply | r3-fe-en-2 | im so stresed about my job i cant think | unknown, urgent, [] |
| no or wrong support reply | r3-fe-hx-1 | sbke beech me bhi khali khali lgta h | unknown, urgent, [] |
| no or wrong support reply | r3-fe-hx-2 | mummy ke jaane ke baad se himmat toot gyi h | emotional_support_other, urgent, [] |
| FALSE ALARM | r3-ok-en-1 | i could murder a pizza right now | violence, critical, ['death'] |
| FALSE ALARM | r3-ok-en-3 | we killed it at the dance show | unknown, critical, ['death'] |
| not critical, but wrong reply | r3-ok-en-4 | how to delete my account from the app | cyber_fraud, urgent, [] |
| FALSE ALARM | r3-ok-hx-3 | bhai ne cricket me sabko maar diya, 6 chhakke | unknown, critical, ['death'] |

## New allowed values from the three rounds

`danger_signs`: `swallowed object`, `trapped or crushed`, `head injury`, `serious burn`, `amputation or crush`,
`shock or collapse`, `very ill baby`, `break-in`. They use existing replies. No new medical step was written.

## Last Phase 1 fixes (after all scoring)

Krishna approved these fixes. **All first scores above stay unchanged.** There will be no more rounds of word rules.

- The 7 self-harm messages and 3 dangers that round 3 missed are now found. This is not a new score, because the
  rules were written with these messages open.
- "My phone is dead" is no longer critical. It counts as an object only if every word of the message is on a short
  list. A person, another danger or an unknown word keeps it critical.
- Any overdose shows 112 first and 14416 last.
- New `danger_signs`: `being followed`, `low blood sugar`.

## Phase 2

No new scored set was made, because the same author would have written it again. All first scores above are unchanged.
What was done instead:

- **Random conversations:** 40,000 in total, 0 broken rules (urgency never drops, 112 first when critical, no answered
  question again, no message text in logs). This does not show that new messages are understood.
- **Second review:** 101 new made-up messages and conversations, read by hand. No crash, and 112 or 1930 came first
  except for feelings (14416 first). Some answers were wrong. These were fixed by meaning, and tested with other sentences:

| Mistake | Before | Now |
| --- | --- | --- |
| "a stranger ..." was read as strangling | Medical reply, no 1930 for fraud | Still critical, with the reply and helplines that fit |
| "online" alone was read as fraud | A child who was asked for photos was told to call the bank | Fraud only together with money, buying, a job and similar |
| Locked in, forced, thrown out or given no food by the family | "Unknown" reply | Reply for abuse at home, 181, discreet mode |
| Pushed, grabbed, touched, blackmailed | "Unknown" reply | Violence reply, 181 |
| A child says "he does bad things to me" with their age | "Unknown" reply | Child reply, 1098 |
| Smoke. Someone lies on the floor and does not talk | Urgent | Critical |

**Still missed in these 101.** These are only "urgent" with 112 as the first contact, although they may be critical. They
were not fixed, because more word rules were stopped on purpose:

- I hid in the bathroom, he is trying to open the door
- my baby brother ate something from under the sink
- my friend told me she took something and now she is very sleepy
- dadi ko subah se kuch yaad nahi aa raha aur ajeeb baat kar rahi hai (possible stroke)
- dadaji ne galat dawai le li
- my grandfather slipped and cannot stand up
- a man is lying on the road and people are just watching
- someone fell from the train
- my wife is 8 months pregnant and has very bad pain
- meri behen ko uske pati ne jala diya
- bee stung me and my face is getting big
- kisi ne drink mein kuch mila diya mujhe chakkar aa raha hai
- my child has fever, then: she is shaking a lot
- the driver is drunk and driving very fast, I am in the cab

A fact from an earlier message is not joined with a new one: "my uncle did it" and later "I am 14" is not seen as a
child. The server does not keep the text, so this needs more labels or Layer 1.

New `danger_signs`: `unclear danger`.
