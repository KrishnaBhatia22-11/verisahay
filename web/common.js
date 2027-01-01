"use strict";

// Shared by the page and the About page: language, text size, colours, "Hide this page" and the offline copy.
// Nothing is saved here: no cookie, no storage. Every text goes in with textContent, so nothing can run as code.

const HIDE_TO = "https://www.google.com/";
const byId = (id) => document.getElementById(id);
const root = document.documentElement;
let language = "english"; // of the page
let chosen = false; // the person pressed a language, here or on the other page. Until then the API finds it in every message
const t = (key) => TEXTS[language][key];
const beforeHiding = []; // what the page clears before it disappears
const afterLanguage = []; // what the page draws again in the new language
let lastWork = () => null; // what "Hide" waits for, a moment at most
let mayReload = () => true; // may a new version replace the page now?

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

function addSource(parent, address, name) {
  if (!address.startsWith("https://")) return;
  const link = add(parent, "a", name || address.replace(/^https:\/\/(www\.)?/, ""), "source");
  link.href = address;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
}

// The bar with the numbers has more lines in some languages. Nothing may end up behind it.
function leaveRoomForBar() {
  const bar = document.querySelector(".top");
  if (bar) root.style.scrollPaddingTop = `${bar.offsetHeight + 8}px`;
}

// ---------- language, size and colours. The other page gets them in the address, after "#"

const SIZES = ["", "large", "largest"];

function carry() {
  const choice = [language, root.dataset.colours, root.dataset.size].filter(Boolean).join("-");
  for (const link of document.querySelectorAll("a[data-page]")) link.href = `${link.dataset.page}#${choice}`;
}

function setLanguage(name) {
  language = name;
  root.lang = LANG[name];
  for (const element of document.querySelectorAll("[data-t]")) element.textContent = t(element.dataset.t);
  for (const element of document.querySelectorAll("[data-label]")) element.setAttribute("aria-label", t(element.dataset.label));
  for (const element of document.querySelectorAll("[data-example]")) element.placeholder = t(element.dataset.example);
  for (const button of document.querySelectorAll("[data-language]")) {
    button.setAttribute("aria-pressed", String(button.dataset.language === name));
  }
  for (const draw of afterLanguage) draw();
  carry();
  leaveRoomForBar();
}

function setColours(name) {
  root.dataset.colours = name;
  byId("night").dataset.label = name === "night" ? "day" : "night"; // the button says what it does: a sun at night
  byId("night").setAttribute("aria-label", t(byId("night").dataset.label));
  carry();
}

function startPage() {
  const given = location.hash.slice(1).split("-");
  setColours(given.includes("night") || (!given.includes("day") && matchMedia("(prefers-color-scheme: dark)").matches) ? "night" : "day");
  root.dataset.size = given.find((part) => part && SIZES.includes(part)) || "";
  const known = Object.keys(TEXTS).find((name) => given.includes(name));
  chosen = Boolean(known);
  setLanguage(known || (/^hi\b/i.test(navigator.language) ? "hindi" : "english"));
}

// The start page and the About page replace each other. Otherwise "Back" could still find one of them after "Hide this page".
for (const link of document.querySelectorAll("a[data-page]")) {
  link.addEventListener("click", (event) => {
    if (link.target === "_blank" || event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    location.replace(link.href);
  });
}

byId("night").addEventListener("click", () => setColours(root.dataset.colours === "night" ? "day" : "night"));
byId("size").addEventListener("click", () => {
  root.dataset.size = SIZES[(SIZES.indexOf(root.dataset.size || "") + 1) % SIZES.length];
  carry();
  leaveRoomForBar();
});
for (const button of document.querySelectorAll("[data-language]")) {
  button.addEventListener("click", () => {
    chosen = true;
    setLanguage(button.dataset.language);
  });
}
window.addEventListener("resize", leaveRoomForBar);

// ---------- hiding

// The other tabs of this page hide too, for example an About page that was opened before.
const tabs = window.BroadcastChannel ? new BroadcastChannel("hide") : null;
if (tabs) tabs.onmessage = () => hidePage(false);

// First everything disappears, then another website opens in place of this page. So Back does not come here.
async function hidePage(tellOthers = true) {
  if (tellOthers) tabs?.postMessage("hide");
  for (const clear of beforeHiding) clear();
  document.title = "Home";
  byId("icon").href = "art/plain.svg";
  document.body.replaceChildren();
  document.body.className = "gone";
  // Deleting the offline copy takes a moment. Nobody waits longer than this, and the page is empty already.
  await Promise.race([Promise.allSettled([forgetOfflineCopy(), lastWork()]), new Promise((done) => setTimeout(done, 300))]);
  location.replace(HIDE_TO);
}
byId("hide").addEventListener("click", () => hidePage());

// ---------- the offline copy: only the files of the page, never a message. See sw.js

const isQuiet = () => document.body.classList.contains("quiet");
let registering = null;
const workers = navigator.serviceWorker; // missing in an old browser and on an address without HTTPS

function keepOfflineCopy() {
  if (!workers) return;
  const hadOne = Boolean(workers.controller);
  workers.addEventListener("controllerchange", () => {
    if (hadOne && mayReload()) location.reload(); // a new version is ready and nobody has written anything yet
  });
  window.addEventListener("load", () => {
    if (!isQuiet() && !document.body.classList.contains("gone")) registering = workers.register("sw.js").catch(() => {});
  });
}

// In the quiet mode and with "Hide this page", the copy goes away too. The browser keeps its own history.
async function forgetOfflineCopy() {
  if (!workers) return;
  await registering; // it may still be on its way. If the page leaves before, the worker sees that no page is open, and deletes the copy
  try {
    for (const found of await workers.getRegistrations()) {
      for (const worker of [found.installing, found.waiting, found.active]) worker?.postMessage("forget");
      await found.unregister();
    }
    for (const name of await caches.keys()) await caches.delete(name);
  } catch {
    // a browser that forbids this keeps no copy either
  }
}
