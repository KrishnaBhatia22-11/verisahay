# Decisions

Each line: what we chose, what we did not choose, and why.

| Decision | Rejected option | Why |
| --- | --- | --- |
| Rules can only raise urgency | Lower it again when the user says "all fine" | A person may be forced to write that, or be wrong. Cost: a session stays critical for up to 60 minutes |
| Unclear counts as urgent | Ask first, then decide | Questions cost time in an emergency |
| Stop writing word rules after three rounds | A fourth round | Round 3 brought no gain on new messages |
| Fixed replies | Text written by an AI | Every sentence can be reviewed, and nothing can be invented |
| Phone numbers in one file | Numbers inside the replies only | One place to check, with source and date |
| Logic without FastAPI | Everything in the HTTP file | An MCP server can use the same logic later |
| Store labels, never text | Store the chat to improve the app | A leak of such texts could put a victim in danger |
| Memory by default, SQLite if wanted | A database by default, or PostgreSQL now | No setup, no file on disk that must be protected. SQLite is part of Python |
| Work from memory while the database fails | Return an error | Help must not depend on a database |
| Never delete a damaged database file | Make a new one automatically | A person should decide about lost data |
| Store a hash of the session ID | Store the ID | Someone with the file cannot continue a session |
| A wrong setting uses a safe value and is logged by name | Stop at the start, or log the value | The app must run, and the value could be a key |
| An unclear `REQUIRE_REVIEW` counts as on | Counts as off | On is the strict choice |
| An old contact stays visible | Hide it | A number that is probably right is better than none. 112 can never be hidden |
| Contacts without a request limit | One limit for everything | A limited user must still find a helpline |
| Limit by connection address | Trust `X-Forwarded-For` | Anyone can write that header |
| 10,000 sessions | 1,000 | With 1,000, one client could push out the sessions of others in about 8 minutes |
| "Strange" or "stranger" alone is urgent, never normal | Keep it critical, because "strang" also finds "strangled" | Krishna decided. Real strangling and any other danger in the message stay critical |
| The error for a too long message names 112 | Only name the wrong field | A long message can be about an emergency. The text itself is never repeated |
| Hide too many numbers in the mask | Only hide exact formats | A hidden amount is a small loss, a leaked phone number is not |
| A test set is scored once and then kept | Improve the rules and score again | A second score on known messages looks better than the truth |
| Break the code on purpose with our own script | A tool such as mutmut | No new dependency, and we choose the mistakes that matter for safety |
| A source check by an AI, with a label on every answer | Wait for a doctor and a lawyer | Krishna decided. It is weaker than a review, so the label says it in every language |
| A guide only when exactly one fits | Show the most likely one | A wrong guide can harm. The general reply always starts with 112 |
| With a gas leak, 112 is in step 4 | 112 in step 1, as in other critical cases | Using a phone inside a room full of gas is dangerous. First go out. 112 stays the first contact. Krishna agreed |
| The user as the patient gets the guide with "you" | Only the general reply, or "the person" | The steps matter, and the words must fit. Guides that need a helper, such as choking, are not shown |
| Poisoning guide only for a child or a clear accident | For every poisoning | An adult may have done it on purpose. Then the general reply also shows 14416 |
| Low sugar guide only when diabetes is mentioned | For every "low sugar" | Sugar is wrong in many other cases |
| Rights after the steps, with a label | A new field in the API | The contract stays the same. Emergency steps come first |
| The 2027 fraud rule only when the date is clear | Show it to everyone from 2027 | It does not apply to older fraud |
| Wash an animal bite for at least 15 minutes | 10 minutes as in the ASHA manual | WHO says 15. Rabies is nearly always deadly |
| Injector first, 112 in the same step | 112 first | The source says to use it at once. The step also names 112, so nobody waits with the call |
| An old injury with a guide stays urgent | "Normal", as for other old incidents | A bite can cause rabies weeks later |
| Correct typing mistakes only in a short list of English danger words | A spell checker for all words | It can only add a danger. Real words next to one, such as "heard" and "threat", are never changed |
| A page without a framework | React or similar | One form and one list. No build step, and nothing is loaded from outside |
| The page asks triage and chat at the same time | Only chat | 112 is on the screen even if chat is slow or fails |
| The page tells the user that a message is too long | Cut it at 2000 characters | The danger could be in the part that is cut off |
| "Hide this page" replaces the page | Open a new tab | With a new tab, the chat would still be behind it |
| High sugar, or insulin that was not taken, switches off the guide that gives sugar | Read "diabetic and confused" as low sugar every time | The NHS page on high blood sugar calls confusion or drowsiness with high sugar an emergency. The general 112 reply says no food |
| "My nose is bleeding" is critical, "nosebleed" alone is urgent | Make both urgent, as the guide suggests | Krishna decided. "Bleeding" was critical before, and no urgency may go down. 112 comes first, then the nosebleed guide |
| The battery guide does not mention honey | Tell people to give honey, as US pages do | No Indian or British source was found for it. The guide says to give nothing to eat or drink |
| No disinfectant in the animal bite guide | Add it as a step | India's rabies programme lists it as a step with clinic supplies. People at home have soap and water |
| A lost child: 112 first, then 1098 | 1098 first | Own caution. Krishna read https://pib.gov.in/PressReleasePage.aspx?PRID=1942873: 1098 is for "children in difficult situations", and lost children are not named |
| An acid attack shows the chemical burn steps between the violence steps | Only the violence steps, or only first aid | Rinsing cannot wait. Going to a safe place stays first, 112 is in step 2, and the helplines, the police advice and the rights stay |
| Spilled acid is an accident | Every "acid" is an attack | "Acid fell on my hand" needs rinsing and no police advice. It stays critical. If it is unclear, it counts as an attack |
| Gas wins over electricity, and water wins over a seizure | The general reply when two guides fit | Krishna decided. "Do not touch any switch" and "do not go into the water" protect the helper |
| The label "the user is a child" is stored for at most 60 minutes | Forget it after the message | "I am 14", and later "my dad hits me", must show 1098. It is private, like the other labels |
| Somebody who sees violence gets their own text | "This is not your fault" for everybody | That text is for the victim. If the user is also a victim, the text for the victim is shown |
| Only "bachao", "save me", "help" or "help me" is critical, with the sign `call for help` | Every message with "help" | "Help me with my homework" is no emergency. "Please help" alone stays urgent, as before |
| With asthma, "saans nahi aa rahi" shows the inhaler guide after 112 | First check if the person is awake | In Hindi it also means "cannot get enough air". "Unconscious" or "stopped breathing" still shows the general steps |
| The rules read first, and a critical reply goes out without the AI | Ask the AI for every message | Nobody waits for 112, and an attack on the AI cannot reach a critical reply |
| The findings of the AI are stored apart from the labels of the rules (`Session.ai`) | One list for both | The rules give exactly the same labels as without an AI. That can be tested |
| Who decides about the guide: 1. a refusal, or a reply about this chat, 2. any danger, 3. the guide or incident of the rules, 4. the AI | The AI wins, or the newest wins | A guide that the rules chose for a danger is never replaced. The AI only fills the place of a general reply |
| A guide of the AI that is only for a danger also counts as that danger | Only a guide | "Snakebite" without the danger would show 112 too late |
| Only the rules may choose the guides for low sugar and poisoning | Trust the AI like with the others | Krishna decided. Sugar is wrong with high sugar. Poisoning may be on purpose, and then 14416 must be shown |
| One unknown label, and the whole answer is thrown away | Keep the labels that are valid | Krishna decided. The price: a danger in the same answer is lost. Count how often it happens in the first live practice run, then decide again. It has its own code, `unknown_label`. Broken JSON or a wrong shape is `bad_answer`. The report shows both counts. The label itself is never logged or saved |
| A second emergency in the same chat gets its own steps (`app/second_incident.py`). The labels of the whole chat stay | Forget the first incident, or ask "is this something new?" | "A dog bit me" after a fraud still said "Call 1930". The urgency never goes down, and after a critical incident 112 stays first. Only the rules decide this, never the AI |
| If a second message could belong to the first incident, the first answer stays | Always show the newest | Self-harm and child abuse are never replaced. Money never comes before a danger or before violence. A burn, a head injury or a nosebleed after violence, and a symptom after a road accident, may come from it. Somebody who cannot breathe comes before a bite. The gas and electric shock rules stay, because they protect the helper |
| `/v1/triage` never asks the AI, but dangers that were found earlier in the chat still count | Triage only knows the rules | Krishna decided. A critical chat stays critical. Triage reads stored labels and never waits for the AI |
| The store is not locked during the AI call. After it, the newest labels are read again | Lock during the call | A slow AI would stop every chat. A chat that was deleted in between stays deleted |
| The time limit is our own clock around a thread | Only the time limit of the package | The package counts parts of a call, not the whole call |
| `generate_content` | The newer Interactions API | The newer one stores the text by default |
| `gemini-3.5-flash-lite` | A bigger or an older model | Stable, quick, with a free tier, and no end date is announced ([prices](https://ai.google.dev/gemini-api/docs/pricing)). Its quality here is not measured yet |
| `allow_ai` must be a real `true`, for each message | Remember it for the chat | The user can change their mind. "yes" or 1 could be a mistake of a client |
| Azure: one process, one request limit for everybody | Read the address from `X-Forwarded-For` | Sessions are in memory. Anyone can write that header, and we found no safe way in the documentation |
| Azure: sign in from GitHub with OpenID Connect | A stored password or publish profile | There is nothing to steal |
| `USE_AI` stays `0` on every public address | Switch it on for a public demo | Krishna decided. The free service forbids private messages, and nobody can check who writes |
| `/v1/health` says only whether an AI is connected | Say why not, or name the model | The page needs yes or no. More would only help an attacker |
| A very short reply without a clear language keeps the language of the chat | Read every message alone | "aaj" in a Hinglish chat was answered in English. A clear message still switches, and the language button wins. Only the name of the language is stored |
| If somebody does not breathe or wake up after an accident or an attack, the two breathing steps come right after the first two steps | Keep only "stop the bleeding" and "do not move them" | The steps are the ones of the medical guide, with the same sources. Nobody else gets them, and never the patient |
| 108 is shown next to 112 and 102, with "may not work in every state" | Only 112 and 102 | The page of the National Health Mission names it for emergencies. 112 stays first |
| MCP is part of the same app, and does not exist without `MCP_KEY` | A second program, or open for everybody | One set of limits and privacy rules. A key that is missing or too short closes the door |
| MCP never asks the AI | A field `allow_ai` as in the API | An agent cannot agree for a person |
| `mcp` 2.4.0 | Our own JSON-RPC code, or 2.4.1 | The official package of the protocol. 2.4.1 was only 9 days old |
| `playwright` 1.66.0, only for tests, with the Chrome of the computer | Looking by hand only | Cut text and weak contrast were found by measuring, not by eye |
| The page is an illustrated guide, one step at a time in danger | A chat with bubbles | One thing to do, one picture, one button |
| All steps at once for violence at home, without pictures and sound | One at a time as in other dangers | A short look must be enough, and the screen must not draw attention |
| The page looks up picture, source and reason by the text of a step (`web/steps.js`) | New fields in the API | The contract stays the same for everybody who already uses it |
| A reason is shown only if the official page that we opened gives it | Write a plausible reason for every step | A reason from memory can be wrong. Without one, the page says so |
| No voice button for Hinglish | An English or Hindi voice | Both read it wrongly |
| The font Anek for both scripts | Two fonts, or a font from a server | One look in all languages. The large Hindi file is loaded only for Hindi |
| 112, 108 and 1098 are fixed in the HTML of both pages, and always visible | Show them after the answer | They must not depend on a script, on the internet or on what the rules understood. Checked on [112.gov.in](https://112.gov.in/) and on the page of the [National Commission for Women](https://www.ncw.gov.in/other-useful-helplines/) on 1 January 2027 |
| One calm line at the end of each page, and everything else on the About page | A warning next to every answer | People stop reading a warning that is everywhere. The measured results are on the About page unchanged, and a test compares them |
| A choice shows its fixed guide at once, from `web/guides.js` | Ask the API first | It also works without internet. The file is made by the functions of the API, so the steps are the same |
| Poisoning and low sugar are not in the list of closer choices | Offer all guides | They need a question first: sugar is wrong with high sugar, and poisoning may be on purpose |
| Without internet the page does not judge a message | Copy the word rules to the page | Two sets of rules would drift apart. The page names 112 and shows the six choices |
| "Thoughts of hurting myself" has only text, all steps at once and no pictures | Pictures and one step at a time | It should stay calm. The steps are from the [NHS](https://www.nhs.uk/mental-health/feelings-symptoms-behaviours/behaviours/help-for-suicidal-thoughts/), the number from the Ministry of Health |
| An agreement about the AI after an explanation | A box to tick | First what is sent and to whom, then the question |
| The place is shown and never sent to the server | Send it with the message | Nobody can lose what was never stored. The person reads it out or copies it |
| The quiet mode deletes the offline copy | Keep it for the next visit | A hidden visit counts more than a quick second one. The next visit makes a new copy |
| The fair test compares with what the writer of a message said | An AI or the developer labels the messages | Nobody from the project can bend the result. It can be scored once |
| After a tapped choice, later answers in that chat never show less urgency than the choice | Believe the newest message | "Asthma attack", and then "he is 8", lost the step with 112 |
| The name of a closer choice is put in front of the next message | A new field in the API | The contract stays the same. A test sends every name in three languages |
| A scream next door counts as abuse only if the message gives no other reason | Always | Gas, fire, a fall and an accident need their own steps first |
| No closer choice for a small cut | Offer it | It is no emergency, and the rules read "my grandfather" after it as a severed finger |
| "Attack or threat", and then "my husband beats me", gives the quiet page for violence at home | The pressed button always wins | The victim needs the helpline for women, and a page that can be hidden |
