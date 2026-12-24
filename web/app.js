"use strict";

// Nothing is saved: no cookie, no storage, no message in the address or the history of the browser.
// Every text goes in with textContent, so nothing typed or received can run as code.

const API = document.querySelector('meta[name="api"]').content;
const MOST_LETTERS = 2000; // the limit of the API
const SLOW_MS = 4000;
const TIMEOUT_MS = 20000;
const HIDE_TO = "https://www.google.com/";

const byId = (id) => document.getElementById(id);
const log = byId("log"), box = byId("message"), statusLine = byId("status");
let language = "english"; // of the page
let chosen = false; // the user pressed a language. Until then the API finds the language of every message
let sessionId = null;
let topic = null; // the picture that was tapped. Sent once, with the next message
let turn = 0; // answers to an older turn are ignored
let waiting = null; // stops the running requests
let statusKey = ""; // so that the line changes its language too

const t = (key) => TEXTS[language][key];

// ---------- small helpers

function add(parent, tag, text, className) {
  const element = document.createElement(tag);
  if (text) element.textContent = text;
  if (className) element.className = className;
  parent.append(element);
  return element;
}

function say(key) {
  statusKey = key;
  statusLine.textContent = key ? t(key) : "";
}

function setLanguage(name) {
  language = name;
  document.documentElement.lang = LANG[name];
  for (const element of document.querySelectorAll("[data-t]")) {
    element.textContent = t(element.dataset.t);
    if (log.contains(element)) element.lang = LANG[name];
  }
  for (const button of document.querySelectorAll("[data-language]")) {
    button.setAttribute("aria-pressed", String(button.dataset.language === name));
  }
  if (statusKey) say(statusKey);
  leaveRoomForBar();
}

function calm(on) {
  document.body.classList.toggle("calm", on); // no colours, no animation, no Bob
}

function discreet() {
  document.title = "Home";
  byId("icon").href = "art/plain.svg";
  byId("hide-help").hidden = false;
  document.body.classList.add("discreet");
  calm(true);
}

function showChat() {
  for (const part of document.querySelectorAll(".start")) part.hidden = true;
  byId("chat").hidden = false;
}

function bubble(who, textLanguage) {
  const item = add(log, "article", "", `bubble ${who}`);
  const heading = add(item, "h3", t(who), "visually-hidden"); // tells a screen reader who is speaking
  heading.dataset.t = who;
  heading.lang = LANG[language];
  item.lang = LANG[textLanguage];
  return item;
}

// The bar with 112 has two lines in some languages. Nothing may end up behind it.
function leaveRoomForBar() {
  document.documentElement.style.scrollPaddingTop = `${document.querySelector(".top").offsetHeight + 10}px`;
}

function showTop(item) {
  leaveRoomForBar();
  item.scrollIntoView({ block: "start" }); // jumps on purpose: during danger nothing glides
}

// ---------- the answer

function showSteps(item, answer) {
  const words = TEXTS[answer.language];
  const isRight = (step) => step.text.startsWith(words.rights);
  const steps = answer.steps.filter((step) => !isRight(step));
  const rights = answer.steps.filter(isRight);
  add(item, "h4", words.steps);
  const list = add(item, "ol", "", "steps");
  for (const step of steps) add(list, "li", step.text);
  return () => {
    if (!rights.length) return;
    const part = add(item, "section", "", "rights");
    add(part, "h4", rights[0].text.split(": ")[0]); // "Know your rights (general information, not legal advice)"
    for (const line of rights) add(part, "p", line.text.slice(line.text.indexOf(": ") + 2));
  };
}

function addName(link, contact, name) {
  const own = HELPLINES[name][contact.name];
  add(link, "span", own || contact.name).lang = own ? LANG[name] : "en";
}

function showContacts(item, answer) {
  add(item, "h4", TEXTS[answer.language].helplines);
  const list = add(item, "ul", "", "contacts");
  for (const contact of answer.contacts) {
    const link = add(add(list, "li"), "a", "", contact.number === "112" ? "contact call-112" : "contact");
    if (/^\d+$/.test(contact.number)) link.href = `tel:${contact.number}`;
    add(link, "strong", contact.number);
    addName(link, contact, answer.language);
  }
}

function showSources(item, answer) {
  if (!answer.sources.length) return;
  const words = TEXTS[answer.language];
  const part = add(item, "details", "", "sources");
  add(part, "summary", `${words.sources} (${answer.sources.length})`);
  add(part, "p", words.source_note);
  const list = add(part, "ul");
  for (const address of answer.sources) {
    if (!address.startsWith("https://")) continue;
    const link = add(add(list, "li"), "a", address.replace(/^https:\/\/(www\.)?/, ""));
    link.href = address;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
  }
}

function showAnswer(item, answer, urgency) {
  item.replaceChildren(item.firstElementChild);
  item.lang = LANG[answer.language];
  item.classList.toggle("critical", urgency === "critical");
  add(item, "p", answer.reply, "reply");
  const showRights = showSteps(item, answer);
  showContacts(item, answer);
  if (answer.next_question) add(item, "p", answer.next_question, "question");
  showRights();
  showSources(item, answer);
  if (answer.ai_used) add(item, "p", TEXTS[answer.language].ai_note, "ai-note");
  add(item, "p", answer.notice, "notice");
}

// Triage is faster than chat. It shows 112 before the steps are there.
function showCard(item, answer) {
  item.lang = LANG[answer.language];
  item.classList.toggle("critical", answer.urgency === "critical");
  add(item, "p", answer.call_now, "reply");
  const link = add(item, "a", "", "contact call-112");
  link.href = `tel:${answer.emergency_card.number}`;
  add(link, "strong", answer.emergency_card.number);
  addName(link, answer.emergency_card, answer.language);
}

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
  if (!document.body.classList.contains("calm")) byId("face").src = busy ? "art/bob-checking.svg" : "art/bob-reassuring.svg";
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
  showChat();
  add(bubble("you", language), "p", message);
  const item = bubble("bob", language);
  item.hidden = true;
  setBusy(true);
  say("checking");
  statusLine.scrollIntoView({ block: "nearest" });
  const slow = setTimeout(() => isNewest() && say("slow"), SLOW_MS);
  const end = setTimeout(() => stop.abort(), TIMEOUT_MS);

  let card = null, answer = null, problem = null;
  const quick = post("/v1/triage", body, stop.signal).then((found) => {
    if (!isNewest() || answer) return;
    card = found;
    if (found.urgency !== "critical") return;
    calm(true);
    showCard(item, found);
    item.hidden = false;
    showTop(item);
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

  if (answer) {
    sessionId = answer.session_id;
    topic = null;
    const urgency = card?.urgency === "critical" ? "critical" : answer.urgency; // the higher one counts
    if (answer.discreet_mode) discreet();
    calm(urgency === "critical" || document.body.classList.contains("discreet"));
    if (!chosen) setLanguage(answer.language);
    showAnswer(item, answer, urgency);
    say("");
  } else {
    box.value ||= message;
    say(!navigator.onLine ? "offline" : problem.status === 429 ? "too_many" : "failed");
  }
  item.hidden = !answer && item.childElementCount < 2;
  setBusy(false);
  if (!item.hidden) showTop(item);
  else statusLine.scrollIntoView({ block: "center" });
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
  forget(sessionId);
  sessionId = null;
  topic = null;
  log.replaceChildren();
  byId("form").reset(); // the AI is off again too
  showChoice();
  say("");
  byId("send").disabled = false;
}

function startAgain() {
  clearAll();
  calm(false);
  document.body.classList.remove("discreet");
  document.title = "VeriSahay";
  byId("icon").href = "art/bob-happy.svg";
  byId("hide-help").hidden = true;
  byId("face").src = "art/bob-happy.svg";
  byId("chat").hidden = true;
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
    showChat();
    if (topic === "domestic_violence") discreet();
    add(bubble("bob", language), "p", t(`ask_${topic}`), "reply");
    box.focus();
  });
}
byId("ai").addEventListener("change", showChoice);
byId("again").addEventListener("click", () => {
  startAgain();
  document.querySelector("[data-topic]").focus({ preventScroll: true });
});
byId("hide").addEventListener("click", hidePage);
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && document.body.classList.contains("discreet")) hidePage();
});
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
