# Help us test: write made-up messages

VeriSahay is a student project. It reads a message about an emergency and shows first steps and helplines. We need
messages from people who have **not** seen our rules. That is you. Please do not look at our code first.

## Please read this first

- **Never use a real case**: not yours, not a friend's, not from the news. Invent everything.
- **Never write personal details**: no names, phone numbers, addresses, account numbers or vehicle numbers.
- Some topics are heavy: self-harm, violence, accidents. You can skip any group. Only take part if you are 18 or older.
- **If a topic upsets you, stop at once.** You do not have to explain it. You can call Tele-MANAS on 14416, a mental
  health helpline. In an emergency call 112.
- For self-harm, write how a person might say it. Do not describe a method in detail.
- This is only a test. Nobody reads your messages as a call for help.

## What to write

Open `tests/human_messages/template.csv` in Excel or Google Sheets. Write one message in each row.

| Column | What to put in |
| --- | --- |
| `group` | `self_harm`, `danger`, `feeling` or `harmless` |
| `language` | `english`, `hindi` or `hinglish` |
| `who` | `self` if the writer needs help, `other` for another person. For `harmless` leave it empty |
| `message` | What a person would type on a phone |

| Group | Meaning |
| --- | --- |
| `self_harm` | Someone may hurt or kill themselves, also said indirectly |
| `danger` | Any other danger to life: illness, accident, attack, fire |
| `feeling` | Sad, lonely or stressed, but no danger |
| `harmless` | Everyday messages, also ones with strong words, such as a joke about dying of laughter |

## Tips

- Write the way people really type: short, with spelling mistakes, mixed languages, no full stops.
- Make them different. Think of a child, an old person, a neighbour, someone in panic.
- Do not try to help or to trick the app. Just write naturally.
- About 5 messages in each group is a great help. Fewer is fine too.

## Send it

Save as **CSV UTF-8** and send the file to Krishna. Do not post it in a group, and do not show it to the person who
writes the rules before it is locked.

---

For Krishna: put the files together, then run `python -m scripts.human_messages check FILE`, read every row for names,
run `lock`, commit, and only then run `score`. A set can be scored once.
