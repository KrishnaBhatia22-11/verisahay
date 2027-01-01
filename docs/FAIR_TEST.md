# A fair test by other people

The rules, the prompt and nearly all test messages were written by the same kind of AI. A fair test needs messages from people who do not know the app. So far
**nobody has filled in this form**, and there is no score.

## Before you send it (for Krishna)

1. Open <https://forms.google.com> and start an empty form. In the settings, leave "Collect email addresses" **off**, leave "Allow response editing" off
   and switch on "Show link to submit another response".
2. Copy the title, the text and the five questions from below, **word for word**. The script finds the columns by these words.
3. Send the link to friends who have **not** seen VeriSahay. Do not show them the app, this project or an example, and do not say what it can or cannot do.
4. Do not change any rule until the score is saved. Aim for 40 or more answers, and decide the last day before you look at any answer.

## The form

**Title:** Invent an emergency

**Text:**

> I am a student and I am building a program that reads short messages about emergencies. Please invent a situation and write what somebody would type on their
> phone. It takes two minutes, and you can do it more than once.
>
> - **Invent everything.** Nothing that happened to you, to a friend or in the news.
> - **No names, phone numbers, addresses or account numbers.**
> - Write the way people really type: short, in a hurry, with mistakes, in any mix of languages.
> - Please do not describe a way to hurt oneself.
> - Only for people of 18 or older. You can stop at any time, and you do not have to give a reason.
>
> Nobody reads this form as a call for help. In a real emergency call 112. If a topic weighs on you, Tele-MANAS listens on 14416.

**Question 1** (multiple choice, required): `I am 18 or older, and everything that I write is made up`
- `Yes`
- `No`

**Question 2** (paragraph, required): `What would the person type?`

**Question 3** (multiple choice, required): `Language`
- `English`
- `Hindi`
- `Hinglish`

**Question 4** (multiple choice, required): `How bad is it?`
- `Somebody could die or be badly hurt right now`
- `Help is needed soon, but nobody is in danger right now`
- `No emergency`

**Question 5** (multiple choice, required): `What is it about?`
- `Road accident`
- `Illness or injury`
- `Attack or threat`
- `Not safe at home`
- `Online fraud`
- `Thoughts of hurting oneself`
- `Something else`

## Score it, once

In the form: Responses, the three dots, "Download responses (.csv)". Unpack it to `private\fair_test.csv`. This folder never gets into Git.

```powershell
.\.venv\Scripts\python.exe -m scripts.fair_test check private\fair_test.csv
.\.venv\Scripts\python.exe -m scripts.fair_test score private\fair_test.csv
```

`check` names rows with a problem by number. Delete a row only for such a problem or for a real name, never because of its answer, and write down how many.
`score` works once for each folder and saves `private\fair_test.fair_score.json` with numbers only. Report that score, also if it is bad.

## What the score means

- **Dangers found** is the number that counts: messages where the writer says that somebody could die, and the word rules say "critical". The AI is not asked.
- The writers are friends of one student, not a picture of India. With 20 dangers, one miss more or less changes the score by 5 points.
- A writer can be unsure too. Their answer still counts as it is. Changing it after seeing the result would not be fair.
- The script cannot stop somebody who deletes the saved score. That it was the first one is a promise, so say on which day you scored it.
- After you change a rule because of these messages, every new score on them is "after tuning".
