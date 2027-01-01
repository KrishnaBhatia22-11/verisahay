"use strict";

// Nothing is saved: no cookie, no storage, no message in the address or the history of the browser.
// Every text goes in with textContent, so nothing typed or received can run as code.

const API = document.querySelector('meta[name="api"]').content;
const MOST_LETTERS = 2000; // the limit of the API
const SLOW_MS = 4000;
const TIMEOUT_MS = 20000;
const HIDE_TO = "https://www.google.com/";

const byId = (id) => document.getElementById(id);
const root = document.documentElement;
const card = byId("card"), box = byId("message"), statusLine = byId("status");
let language = "english"; // of the page
let chosen = false; // the user pressed a language. Until then the API finds the language of every message
let sessionId = null;
let topic = null; // the choice that was tapped. Sent once, with the next message
let turn = 0; // answers to an older turn are ignored
let waiting = null; // stops the running requests
let statusKey = ""; // so that the line changes its language too
let shown = null; // the answer on the screen: { answer, steps, urgency, at, all }

const t = (key) => TEXTS[language][key];

// ---------- small helpers

function add(parent, tag, text, className) {
  const element = document.createElement(tag);
  if (text) element.textContent = text;
  if (className) element.className = className;
  parent.append(element);
  return element;
}

function addButton(parent, text, className, action) {
  const button = add(parent, "button", text, className);
  button.type = "button";
  button.addEventListener("click", action);
  return button;
}

function say(key) {
  statusKey = key;
  statusLine.textContent = key ? t(key) : "";
}

function setLanguage(name) {
  language = name;
  root.lang = LANG[name];
  for (const element of document.querySelectorAll("[data-t]")) {
    element.textContent = t(element.dataset.t);
    if (card.contains(element)) element.lang = LANG[name];
  }
  for (const element of document.querySelectorAll("[data-label]")) element.setAttribute("aria-label", t(element.dataset.label));
  for (const button of document.querySelectorAll("[data-language]")) {
    button.setAttribute("aria-pressed", String(button.dataset.language === name));
  }
  if (statusKey) say(statusKey);
  leaveRoomForBar();
}

// Violence at home: grey colours, no pictures, no sound, and another name in the tab.
const isQuiet = () => document.body.classList.contains("quiet");

function beQuiet() {
  document.title = "Home";
  byId("icon").href = "art/plain.svg";
  byId("hide-help").hidden = false;
  document.body.classList.add("quiet");
  stopReading();
}

function showAnswerView() {
  for (const part of document.querySelectorAll(".start")) part.hidden = true;
  byId("answer").hidden = false;
  document.body.classList.add("answering");
  byId("message-label").dataset.t = "more";
  byId("message-label").textContent = t("more");
}

// The bar with 112 has two lines in some languages. Nothing may end up behind it.
function leaveRoomForBar() {
  root.style.scrollPaddingTop = `${document.querySelector(".top").offsetHeight + 8}px`;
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

function addSource(parent, address, name) {
  if (!address.startsWith("https://")) return;
  const link = add(parent, "a", name || address.replace(/^https:\/\/(www\.)?/, ""), "source");
  link.href = address;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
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
  const { answer } = shown;
  const words = TEXTS[answer.language];
  if (!answer.next_question) return;
  const part = add(parent, "section", "", "question");
  add(part, "h3", answer.next_question);
  const row = add(part, "div", "", "choices-row");
  if (YES_OR_NO.has(codeOf(answer.next_question))) {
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
  add(part, "p", words.source_note);
  for (const address of answer.sources) addSource(part, address);
}

function showAnswer(answer, urgency) {
  const words = TEXTS[answer.language];
  const isRight = (step) => step.text.startsWith(words.rights);
  const steps = answer.steps.filter((step) => !isRight(step));
  const same = shown && shown.steps.length === steps.length && shown.steps.every((step, at) => step.text === steps[at].text);
  // The same steps again, for example after "yes": the user stays at the step where they were.
  shown = { answer, steps, urgency, at: same ? shown.at : 0, all: same ? shown.all : urgency !== "critical" || isQuiet() };
  document.body.classList.toggle("critical", urgency === "critical");
  card.replaceChildren();
  card.lang = LANG[answer.language];
  const reply = add(card, "h3", answer.reply, "reply");
  reply.tabIndex = -1;
  const main = add(card, "div", "", "main");
  addSteps(main);
  const side = add(card, "div", "", "side");
  addQuestion(side);
  const numbers = add(side, "section", "", "numbers");
  add(numbers, "h3", words.helplines);
  const list = add(numbers, "ul", "", "contacts");
  for (const contact of answer.contacts) addContact(add(list, "li"), contact, answer.language);
  addRights(side, answer.steps.filter(isRight));
  addSources(side, answer);
  if (answer.ai_used) add(side, "p", TEXTS[answer.language].ai_note, "ai-note");
  add(side, "p", answer.notice, "notice");
  return reply;
}

// Triage is faster than chat. It shows 112 before the steps are there.
function showCard(answer) {
  document.body.classList.add("critical");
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
  return !byId("ai-choice").hidden && byId("ai").checked;
}

// The line about privacy must be true while the AI is on too.
function showChoice() {
  byId("privacy").dataset.t = aiIsOn() ? "privacy_ai" : "privacy";
  byId("privacy").textContent = t(byId("privacy").dataset.t);
}

async function sendMessage(message) {
  const mine = ++turn;
  const isNewest = () => mine === turn;
  const stop = new AbortController();
  waiting = stop;
  const body = { session_id: sessionId, message, incident_type: topic, language: chosen ? language : null };
  // Only chat can use the AI, and only with the tick. Triage never waits for it, so 112 is always quick.
  const chatBody = aiIsOn() ? { ...body, allow_ai: true } : body;
  stopReading();
  showAnswerView();
  byId("said").textContent = `${t("you")}: ${message}`;
  setBusy(true);
  say("checking");
  statusLine.scrollIntoView({ block: "nearest" });
  const slow = setTimeout(() => isNewest() && say("slow"), SLOW_MS);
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
      forget(found?.session_id);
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
  waiting = null;
  setBusy(false);

  if (answer) {
    sessionId = answer.session_id;
    topic = null;
    const urgency = first?.urgency === "critical" ? "critical" : answer.urgency; // the higher one counts
    if (answer.discreet_mode) beQuiet();
    if (!chosen) setLanguage(answer.language);
    const reply = showAnswer(answer, urgency);
    say("");
    showTop(byId("answer"));
    reply.focus({ preventScroll: true });
  } else {
    box.value ||= message;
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
      byId("ai").checked = false; // an old tick that a browser brought back does not count
      byId("ai-choice").hidden = !(found?.ai_available === true);
      showChoice();
    })
    .catch(() => {});
}

// ---------- clearing

function clearAll() {
  turn += 1;
  waiting?.abort();
  waiting = null;
  stopReading();
  forget(sessionId);
  sessionId = null;
  topic = null;
  shown = null;
  card.replaceChildren();
  byId("said").textContent = "";
  byId("form").reset(); // the AI is off again too
  showChoice();
  say("");
  setBusy(false);
}

function startAgain() {
  clearAll();
  document.body.classList.remove("quiet", "critical", "answering");
  document.title = "VeriSahay";
  byId("icon").href = "art/bob.svg";
  byId("hide-help").hidden = true;
  byId("answer").hidden = true;
  byId("message-label").dataset.t = "write";
  byId("message-label").textContent = t("write");
  for (const part of document.querySelectorAll(".start")) part.hidden = false;
  window.scrollTo(0, 0);
}

// First everything disappears, then another website opens in place of this page. So Back does not come here.
function hidePage() {
  clearAll();
  document.title = "Home";
  byId("icon").href = "art/plain.svg";
  document.body.replaceChildren();
  document.body.className = "gone";
  location.replace(HIDE_TO);
}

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
  if ([...message].length > MOST_LETTERS) {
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
for (const button of document.querySelectorAll("[data-language]")) {
  button.addEventListener("click", () => {
    chosen = true;
    setLanguage(button.dataset.language);
  });
}
for (const button of document.querySelectorAll("[data-topic]")) {
  button.addEventListener("click", () => {
    topic = button.dataset.topic;
    showAnswerView();
    if (topic === "domestic_violence") beQuiet();
    const ask = add(card, "h3", t(`ask_${topic}`), "reply");
    ask.dataset.t = `ask_${topic}`;
    window.scrollTo(0, 0);
    box.focus({ preventScroll: true });
  });
}
byId("ai").addEventListener("change", showChoice);
byId("again").addEventListener("click", () => {
  startAgain();
  document.querySelector("[data-topic]").focus({ preventScroll: true });
});
byId("hide").addEventListener("click", hidePage);
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && isQuiet()) hidePage();
});

// Three text sizes. Every length in the styles follows the size of the root.
const SIZES = ["", "large", "largest"];
byId("size").addEventListener("click", () => {
  root.dataset.size = SIZES[(SIZES.indexOf(root.dataset.size || "") + 1) % SIZES.length];
  leaveRoomForBar();
});
function setNight(on) {
  root.dataset.colours = on ? "night" : "day";
  byId("night").setAttribute("aria-pressed", String(on));
}
byId("night").addEventListener("click", () => setNight(root.dataset.colours !== "night"));
setNight(matchMedia("(prefers-color-scheme: dark)").matches);

// The browser can keep a page for its Back button. Then it must be empty.
window.addEventListener("pagehide", () => {
  if (!document.body.classList.contains("gone")) startAgain();
});
window.addEventListener("offline", () => say("offline"));
window.addEventListener("online", () => statusKey === "offline" && say(""));

window.addEventListener("resize", () => document.querySelector(".top") && leaveRoomForBar());
leaveRoomForBar();
showChoice(); // some browsers bring back an old tick after a reload
if (/^hi\b/i.test(navigator.language)) setLanguage("hindi");
askForAi();
