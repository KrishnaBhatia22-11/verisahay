"use strict";

// The page that answers. Nothing is saved: no cookie, no storage, no message in the address or the history of the browser.
// Every text goes in with textContent, so nothing typed or received can run as code. Shared parts are in common.js.

const API = document.querySelector('meta[name="api"]').content;
const MOST_LETTERS = 2000; // the limit of the API
const SLOW_MS = 4000;
const TIMEOUT_MS = 20000;

const card = byId("card"), box = byId("message"), statusLine = byId("status");
const hasMouse = matchMedia("(hover: hover) and (pointer: fine)").matches; // most computers cannot call
let sessionId = null;
let topic = null; // the incident type of the choice that was tapped. Sent once, with the next message
let floor = null; // the choice that was tapped last. Later answers in this chat never show less urgency than it
let lead = null; // a choice that the API has no incident type for. Its name is put in front of the next message
let firstTurn = 0; // of this chat. Older answers belong to a chat that was cleared
let turn = 0; // answers to an older turn are ignored
let waiting = false; // is a request running?
let running = Promise.resolve(); // so that "Hide" can wait a moment for it, and delete the session that it made
let aiAgreed = false; // only the button "I agree" sets it
let statusKey = ""; // so that the line changes its language too
let shown = null; // the answer on the screen: { answer, steps, urgency, at, all, guide }

// ---------- small helpers

function say(key) {
  statusKey = key;
  statusLine.textContent = key ? t(key) : "";
}

afterLanguage.push(() => {
  if (statusKey) say(statusKey);
  if (shown?.guide) showGuide(shown.guide, shown.at, shown.all); // a fixed guide can change its language. An answer stays as it came
});

// Violence at home: grey colours, no pictures, no sound, and another name in the tab.
function beQuiet() {
  document.title = "Home";
  byId("icon").href = "art/plain.svg";
  byId("hide-help").hidden = false;
  document.body.classList.add("quiet");
  stopReading();
  clearPlace();
  forgetOfflineCopy();
}

function showAnswerView() {
  for (const part of document.querySelectorAll(".start")) part.hidden = true;
  byId("answer").hidden = false;
  document.body.classList.add("answering");
  byId("message-label").dataset.t = "more";
  byId("message-label").textContent = t("more");
  byId("topics-title").dataset.t = "topics_offline"; // if they come back, then because something failed
  byId("topics-title").textContent = t("topics_offline");
  box.placeholder = ""; // an example would only disturb now
  delete box.dataset.example;
  const about = byId("about-link");
  about.target = "_blank"; // the steps must stay open
  about.rel = "noopener";
}

function showTop(item) {
  leaveRoomForBar();
  item.scrollIntoView({ block: "start" }); // jumps on purpose: during danger nothing glides
}

// The same code as in scripts/build_page_data.py. It finds the picture and the source of a fixed text again.
function codeOf(text) {
  let value = 0x811c9dc5;
  for (let at = 0; at < text.length; at += 1) value = Math.imul(value ^ text.charCodeAt(at), 0x01000193) >>> 0;
  return value.toString(16).padStart(8, "0");
}

// ---------- one step

function addName(link, contact, name) {
  const own = HELPLINES[name][contact.name];
  add(link, "span", own || contact.name).lang = own ? LANG[name] : "en";
}

function addContact(parent, contact, name) {
  const link = add(parent, "a", "", contact.number === "112" ? "contact call-112" : "contact");
  if (/^\d+$/.test(contact.number)) link.href = `tel:${contact.number}`;
  add(link, "strong", contact.number);
  addName(link, contact, name);
}

// "Why this step?": one line, and the official source. If the source gives no reason, the page says so.
function addWhy(parent, known, words) {
  const names = known[1] ? known[1].split(" ") : [];
  const part = add(parent, "details", "", "why");
  add(part, "summary", words.why);
  add(part, "p", names.length ? words[known[2] || "why_none"] : words.why_own);
  for (const name of names.slice(0, known[2] ? 1 : 2)) addSource(part, SOURCES[name][1], SOURCES[name][0]);
}

function addStep(list, step, number, answer) {
  const words = TEXTS[answer.language];
  const known = STEPS[codeOf(step.text)];
  const item = add(list, "li", "", "step");
  if (known?.[0] && !isQuiet()) {
    const picture = add(item, "img", "", "scene");
    picture.src = `art/${known[0]}.svg`;
    picture.alt = ""; // the text next to it says the same
    picture.width = 360;
    picture.height = 240;
    picture.addEventListener("error", () => picture.remove()); // no internet and no offline copy any more
  }
  const content = add(item, "div", "", "words");
  const sign = add(content, "p", "", "sign");
  add(sign, "span", `${words.step} `, "visually-hidden");
  add(sign, "strong", String(number));
  add(sign, "span", ` / ${shown.steps.length}`, "count");
  add(content, "p", step.text, "text");
  const more = add(item, "div", "", "more");
  const contact = answer.contacts.find((found) => found.number !== "112" && new RegExp(`\\b${found.number}\\b`).test(step.text));
  if (contact && !step.text.includes("112")) addContact(more, contact, answer.language);
  if (known) addWhy(more, known, words);
  if (!more.childElementCount) more.remove();
}

// ---------- the answer

// In danger one step at a time. A chat about violence at home shows all at once, so that a short look is enough.
function addSteps(parent) {
  const { answer, steps } = shown;
  const words = TEXTS[answer.language];
  const part = add(parent, "section", "", "stage");
  part.setAttribute("aria-label", words.steps);
  const list = add(part, "ol", "", shown.all ? "steps all" : "steps one");
  const nav = add(part, "div", "", "nav");
  const draw = () => {
    list.className = shown.all ? "steps all" : "steps one";
    list.start = shown.all ? 1 : shown.at + 1;
    list.replaceChildren();
    const from = shown.all ? 0 : shown.at;
    for (const [at, step] of (shown.all ? steps : [steps[shown.at]]).entries()) addStep(list, step, from + at + 1, answer);
    nav.hidden = shown.all;
    back.disabled = shown.at === 0;
    next.disabled = shown.at === steps.length - 1;
    for (const button of modes.querySelectorAll("button[data-all]")) button.hidden = (button.dataset.all === "yes") === shown.all;
  };
  shown.draw = draw;
  const go = (by) => {
    shown.at = Math.min(Math.max(shown.at + by, 0), steps.length - 1);
    stopReading();
    draw();
    list.tabIndex = -1;
    list.focus({ preventScroll: true }); // a screen reader reads the new step
  };
  const back = addButton(nav, words.back, "back", () => go(-1));
  const next = addButton(nav, words.next, "next", () => go(1));
  const modes = add(part, "div", "", "modes");
  const setAll = (all) => {
    shown.all = all;
    stopReading();
    draw();
    modes.querySelector("button:not([hidden])").focus({ preventScroll: true });
  };
  if (steps.length > 1) {
    addButton(modes, words.all_steps, "", () => setAll(true)).dataset.all = "yes";
    addButton(modes, words.one_step, "", () => setAll(false)).dataset.all = "no";
  }
  addListen(modes);
  draw();
}

function addQuestion(parent) {
  const { answer, guide } = shown;
  const words = TEXTS[answer.language];
  const asksBreathing = guide && CHECK_BREATHING.has(guide);
  const text = guide && !asksBreathing ? words[`ask_${guide}`] || words.ask_more : answer.next_question;
  if (!text) return;
  const part = add(parent, "section", "", "question");
  add(part, "h3", text);
  const row = add(part, "div", "", "choices-row");
  if (asksBreathing) {
    addButton(row, words.yes, "", () => (document.querySelector(".closer button") || box).focus());
    addButton(row, words.no, "", notBreathing);
  } else if (!guide && YES_OR_NO.has(codeOf(text))) {
    for (const key of ["yes", "no"]) addButton(row, words[key], "", () => !byId("send").disabled && sendMessage(words[key]));
  } else {
    addButton(row, words.write_answer, "", () => box.focus());
  }
}

function addRights(parent, rights) {
  if (!rights.length) return;
  const part = add(parent, "section", "", "rights");
  add(part, "h3", rights[0].text.split(": ")[0]); // "Know your rights (general information, not legal advice)"
  for (const line of rights) add(part, "p", line.text.slice(line.text.indexOf(": ") + 2));
}

function addSources(parent, answer) {
  if (!answer.sources.length) return;
  const words = TEXTS[answer.language];
  const part = add(parent, "details", "", "sources");
  add(part, "summary", `${words.sources} (${answer.sources.length})`);
  for (const address of answer.sources) addSource(part, address);
}

function showAnswer(answer, urgency, guide = null) {
  const words = TEXTS[answer.language];
  const isRight = (step) => step.text.startsWith(words.rights);
  const steps = answer.steps.filter((step) => !isRight(step));
  const same = shown && shown.steps.length === steps.length && shown.steps.every((step, at) => step.text === steps[at].text);
  // The same steps again, for example after "yes": the user stays at the step where they were.
  shown = { answer, steps, urgency, guide, at: same ? shown.at : 0, all: same ? shown.all : urgency !== "critical" || isQuiet() };
  document.body.classList.toggle("critical", urgency === "critical");
  card.replaceChildren();
  card.lang = LANG[answer.language];
  const reply = add(card, "h3", answer.reply, "reply");
  reply.tabIndex = -1;
  const main = add(card, "div", "", "main");
  addSteps(main);
  const side = add(card, "div", "", "side");
  addQuestion(side);
  if (guide === "medical_emergency") addCloser(side, words);
  const numbers = add(side, "section", "", "numbers");
  add(numbers, "h3", words.helplines);
  add(numbers, "p", hasMouse ? words.call_mouse : words.call_touch); // nothing is ever called by the page itself
  const list = add(numbers, "ul", "", "contacts");
  for (const contact of answer.contacts) addContact(add(list, "li"), contact, answer.language);
  addRights(side, answer.steps.filter(isRight));
  addSources(side, answer);
  if (answer.ai_used) add(side, "p", TEXTS[answer.language].ai_note, "ai-note");
  return reply;
}

// ---------- fixed guides, from guides.js. They need no internet and no answer of the API

const CHECK_BREATHING = new Set(["road_accident", "medical_emergency"]);
const CLOSER = Object.keys(GUIDES).filter((key) => !document.querySelector(`[data-topic="${key}"]`));

function showGuide(key, at = 0, all = null) {
  const { urgency, contacts, sources, [language]: text } = GUIDES[key];
  shown = null;
  const answer = {
    language,
    reply: text.reply,
    steps: text.steps.map((step) => ({ text: step })),
    contacts: contacts.map(([name, number]) => ({ name, number })),
    next_question: text.question,
    sources,
  };
  const reply = showAnswer(answer, urgency, key);
  if (at || all !== null) {
    shown.at = at;
    shown.all = all;
    shown.draw();
  }
  return reply;
}

function choose(key) {
  const isTopic = Boolean(document.querySelector(`[data-topic="${key}"]`));
  turn += 1; // an answer that is still on its way belongs to something else
  waiting = false;
  setBusy(false);
  stopReading();
  say("");
  topic = isTopic ? (key === "hurt_myself" ? null : key) : "medical_emergency";
  lead = isTopic && key !== "hurt_myself" ? null : key;
  floor = key;
  showAnswerView();
  if (key === "domestic_violence") beQuiet();
  byId("said").textContent = t(key);
  byId("said").dataset.t = key;
  const reply = showGuide(key);
  showTop(byId("answer"));
  reply.focus({ preventScroll: true });
}

function addCloser(parent, words) {
  const part = add(parent, "section", "", "closer");
  add(part, "h3", words.closer);
  const row = add(part, "div", "", "closer-row");
  for (const key of CLOSER) addButton(row, words[key], "", () => choose(key));
}

// Somebody tapped "Asthma attack" and adds "he is 8". Alone that sounds less urgent, but the danger of the choice still counts.
// The steps of the answer stay as they are. Only if it is the same guide without its first step, the whole guide is shown again.
function atLeastTheChoice(answer) {
  const guide = GUIDES[floor][answer.language];
  const others = answer.steps.filter((step) => !guide.steps.includes(step.text));
  const sameGuide = answer.steps.length < guide.steps.length && others.length <= 1 && answer.steps.length - others.length >= 2; // "repeat step 2" has another number
  const emergency = guide.steps.find((step) => step.includes("112"));
  const steps = sameGuide ? guide.steps.map((text) => ({ text })) : answer.steps.some((step) => step.text.includes("112")) ? answer.steps : [{ text: emergency }, ...answer.steps];
  const has112 = answer.contacts.some((contact) => contact.number === "112");
  const first = GUIDES[floor].contacts.filter(([, number]) => number === "112").map(([name, number]) => ({ name, number }));
  return { ...answer, reply: sameGuide ? guide.reply : answer.reply, steps, contacts: has112 ? answer.contacts : [...first, ...answer.contacts] };
}

// "No" alone could mean anything to the API, so a full sentence is sent. If that fails, the general steps for it are shown.
function notBreathing() {
  if (!byId("send").disabled) sendMessage(t("not_awake"), "medical_emergency");
}

// Triage is faster than chat. It shows 112 before the steps are there.
function showCard(answer) {
  document.body.classList.add("critical");
  shown = null; // less urgent steps from before would be wrong now, also if the chat fails
  card.replaceChildren();
  card.lang = LANG[answer.language];
  add(card, "h3", answer.call_now, "reply");
  addContact(card, answer.emergency_card, answer.language);
}

// ---------- reading aloud, with a voice of this device. A voice that sends the text away is never used

const speech = window.speechSynthesis;
const voiceFor = (name) => {
  const wanted = name === "hindi" ? ["hi"] : name === "english" ? ["en-IN", "en"] : []; // no voice reads Hinglish well
  const own = speech ? speech.getVoices().filter((voice) => voice.localService) : [];
  for (const start of wanted) {
    const found = own.find((voice) => voice.lang.replace("_", "-").startsWith(start));
    if (found) return found;
  }
  return null;
};

function stopReading() {
  speech?.cancel();
  for (const button of document.querySelectorAll(".listen")) button.textContent = button.dataset.start;
}

function addListen(parent) {
  const { answer, steps } = shown;
  const voice = voiceFor(answer.language);
  if (!voice || isQuiet()) return;
  const words = TEXTS[answer.language];
  const button = addButton(parent, words.listen, "listen", () => {
    const isReading = button.textContent === words.stop;
    stopReading();
    if (isReading) return;
    const text = new SpeechSynthesisUtterance((shown.all ? steps : [steps[shown.at]]).map((step) => step.text).join(" "));
    text.voice = voice;
    text.lang = voice.lang;
    text.rate = 0.9;
    text.onend = text.onerror = () => (button.textContent = words.listen);
    button.textContent = words.stop;
    speech.speak(text);
  });
  button.dataset.start = words.listen;
}

// Some browsers load their voices late. Then the button comes as soon as there is one.
speech?.addEventListener?.("voiceschanged", () => {
  const modes = document.querySelector(".modes");
  if (shown && modes && !modes.querySelector(".listen")) addListen(modes);
});

// ---------- talking to the API

async function post(path, body, signal) {
  const response = await fetch(API + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    credentials: "omit",
    cache: "no-store",
    signal,
  });
  if (!response.ok) throw Object.assign(new Error("status"), { status: response.status });
  return response.json();
}

// Anything else counts as a failure. Then the user sees the text about 112 and can send again.
function isAnswer(found) {
  return Boolean(TEXTS[found?.language] && found.reply && found.notice && found.steps?.length && found.contacts?.length && found.sources);
}

function setBusy(busy) {
  byId("send").disabled = busy;
  card.setAttribute("aria-busy", String(busy));
}

function aiIsOn() {
  return aiAgreed && !byId("ai-choice").hidden;
}

// The line about privacy must be true while the AI is on too.
function showChoice() {
  const on = aiIsOn();
  byId("ai-ask").hidden = true;
  for (const [id, key] of [["privacy", on ? "privacy_ai" : "privacy"], ["ai", on ? "ai_off" : "ai"]]) {
    byId(id).dataset.t = key;
    byId(id).textContent = t(key);
  }
  byId("ai").setAttribute("aria-expanded", "false");
}

// First what is sent and to whom, then the question. Nothing is switched on by this button alone.
function pressAi() {
  if (aiIsOn()) {
    aiAgreed = false;
    showChoice();
    return;
  }
  const open = byId("ai-ask").hidden;
  byId("ai-ask").hidden = !open;
  byId("ai").setAttribute("aria-expanded", String(open));
  if (open) byId("ai-title").focus();
}

function answerAi(agreed) {
  aiAgreed = agreed;
  showChoice();
  byId("ai").focus();
}

function sendMessage(typed, guideIfItFails = null) {
  running = send(typed, guideIfItFails);
}

async function send(typed, guideIfItFails) {
  const message = lead ? `${t(lead)}. ${typed}` : typed;
  const mine = ++turn;
  const isNewest = () => mine === turn;
  const stop = new AbortController();
  waiting = true;
  const body = { session_id: sessionId, message, incident_type: topic, language: chosen ? language : null };
  // Only chat can use the AI, and only with the tick. Triage never waits for it, so 112 is always quick.
  const chatBody = aiIsOn() ? { ...body, allow_ai: true } : body;
  stopReading();
  showAnswerView();
  delete byId("said").dataset.t;
  byId("said").textContent = `${t("you")}: ${message}`;
  setBusy(true);
  say("checking");
  statusLine.scrollIntoView({ block: "nearest" });
  const slow = setTimeout(() => {
    if (!isNewest()) return;
    say("slow");
    if (!shown) byId("topics-title").parentElement.hidden = false;
  }, SLOW_MS);
  const end = setTimeout(() => stop.abort(), TIMEOUT_MS);

  let first = null, answer = null, problem = null;
  const quick = post("/v1/triage", body, stop.signal).then((found) => {
    if (!isNewest() || answer) return;
    first = found;
    // Steps that are already on the screen for a danger stay there until the new ones come.
    if (found.urgency !== "critical" || shown?.urgency === "critical") return;
    showCard(found);
    showTop(byId("answer"));
  }).catch(() => {}); // chat decides what the user sees
  try {
    const found = await post("/v1/chat", chatBody, stop.signal);
    if (!isNewest()) {
      // The answer is too old to show. Its labels still belong to this chat, unless somebody pressed "Start again" or "Hide".
      if (mine < firstTurn) forget(found?.session_id);
      else sessionId ??= found?.session_id ?? null;
      return;
    }
    if (!isAnswer(found)) throw new Error("not an answer");
    answer = found;
  } catch (error) {
    problem = error;
  }
  if (problem) await quick;
  clearTimeout(slow);
  clearTimeout(end);
  if (!isNewest()) return;
  waiting = false;
  setBusy(false);

  if (answer) {
    sessionId = answer.session_id;
    topic = lead = null;
    let urgency = first?.urgency === "critical" ? "critical" : answer.urgency; // the higher one counts
    if (urgency !== "critical" && floor && GUIDES[floor].urgency === "critical") {
      answer = atLeastTheChoice(answer);
      urgency = "critical";
    }
    if (answer.discreet_mode) beQuiet();
    if (!chosen) setLanguage(answer.language);
    const reply = showAnswer(answer, urgency);
    say("");
    showTop(byId("answer"));
    reply.focus({ preventScroll: true });
  } else {
    if (guideIfItFails) showGuide(guideIfItFails);
    else box.value ||= typed;
    byId("topics-title").parentElement.hidden = false; // the rules did not answer, so the person chooses
    say(!navigator.onLine ? "offline" : problem.status === 429 ? "too_many" : "failed");
    statusLine.scrollIntoView({ block: "center" });
  }
}

function forget(id) {
  if (!id) return;
  fetch(`${API}/v1/sessions/${encodeURIComponent(id)}`, { method: "DELETE", keepalive: true, credentials: "omit" }).catch(() => {});
}

// Nothing waits for this. Until the API says that it has an AI, and after any failure, the choice stays hidden.
function askForAi() {
  fetch(`${API}/v1/health`, { credentials: "omit", cache: "no-store", signal: AbortSignal.timeout(TIMEOUT_MS) })
    .then((response) => (response.ok ? response.json() : null))
    .then((found) => {
      byId("ai-choice").hidden = !(found?.ai_available === true);
      showChoice();
    })
    .catch(() => {});
}

// ---------- clearing

function clearAll() {
  turn += 1; // a running request is not stopped: its answer names the session, and then that is deleted too
  firstTurn = turn;
  waiting = false;
  stopReading();
  forget(sessionId);
  sessionId = null;
  topic = lead = floor = null;
  shown = null;
  aiAgreed = false;
  clearPlace();
  card.replaceChildren();
  delete byId("said").dataset.t;
  byId("said").textContent = "";
  byId("form").reset();
  showChoice();
  say("");
  setBusy(false);
}

function startAgain() {
  clearAll();
  document.body.classList.remove("quiet", "critical", "answering", "place-wanted");
  document.title = "VeriSahay";
  byId("icon").href = "art/mark.svg";
  byId("hide-help").hidden = true;
  byId("answer").hidden = true;
  for (const [id, key] of [["message-label", "write"], ["topics-title", "topics"]]) {
    byId(id).dataset.t = key;
    byId(id).textContent = t(key);
  }
  for (const part of document.querySelectorAll(".start")) part.hidden = false;
  box.dataset.example = "example";
  box.placeholder = t("example");
  byId("about-link").removeAttribute("target");
  window.scrollTo(0, 0);
}
beforeHiding.push(clearAll);
lastWork = () => running;

// ---------- buttons

byId("form").addEventListener("submit", (event) => {
  event.preventDefault();
  if (byId("send").disabled) return;
  const message = box.value.trim();
  if (!message) {
    say("empty");
    box.focus();
    return;
  }
  if ([...message].length + (lead ? [...t(lead)].length + 2 : 0) > MOST_LETTERS) {
    say("too_long"); // the text stays in the box. Cutting it could hide a danger at the end
    box.focus();
    return;
  }
  box.value = "";
  if (matchMedia("(pointer: coarse)").matches) box.blur(); // closes the keyboard, so that the steps can be read
  sendMessage(message);
});
box.addEventListener("keydown", (event) => {
  // Enter also ends a word in a Hindi keyboard, and is a new line on a phone.
  if (event.key !== "Enter" || event.shiftKey || event.isComposing || matchMedia("(pointer: coarse)").matches) return;
  event.preventDefault();
  byId("form").requestSubmit();
});
for (const button of document.querySelectorAll("[data-topic]")) {
  button.addEventListener("click", () => choose(button.dataset.topic));
}
byId("ai").addEventListener("click", pressAi);
byId("ai-yes").addEventListener("click", () => answerAi(true));
byId("ai-no").addEventListener("click", () => answerAi(false));
byId("again").addEventListener("click", () => {
  startAgain();
  document.querySelector("[data-topic]").focus({ preventScroll: true });
});
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && isQuiet()) hidePage();
});

// The browser can keep a page for its Back button. Then it must be empty.
window.addEventListener("pagehide", () => {
  if (!document.body.classList.contains("gone")) startAgain();
});
window.addEventListener("offline", () => say("offline"));
window.addEventListener("online", () => statusKey === "offline" && say(""));

mayReload = () => !chosen && !shown && !waiting && !box.value && byId("answer").hidden;
showChoice();
startPage();
if (!navigator.onLine) say("offline");
askForAi();
keepOfflineCopy();
