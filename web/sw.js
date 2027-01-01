"use strict";

// The offline copy. It holds the files of this list and nothing else: no message, no answer of the API, no place.
// The two lines below are written by scripts/build_page_data.py. A change in any file gives a new version.
const VERSION = "4f6325868c05";
const FILES = ["./", "about-texts.js", "about.html", "about.js", "app.js", "art/bangle.svg", "art/bank.svg", "art/blows.svg", "art/call.svg", "art/call1930.svg", "art/check.svg", "art/cough.svg", "art/cyber.svg", "art/evidence.svg", "art/home.svg", "art/icon-192.png", "art/icon-512.png", "art/icon-maskable-512.png", "art/mark.svg", "art/medask.svg", "art/medical.svg", "art/nofood.svg", "art/noice.svg", "art/nomove.svg", "art/nootp.svg", "art/phone.svg", "art/plain.svg", "art/press.svg", "art/road.svg", "art/safe.svg", "art/shop.svg", "art/shots.svg", "art/sit.svg", "art/speaker.svg", "art/stay.svg", "art/tap.svg", "art/thrust.svg", "art/violence.svg", "common.js", "fonts/AnekLatin.woff2", "guides.js", "manifest.webmanifest", "place.js", "steps.js", "style.css", "texts.js"];
// Large, and only needed for Hindi: kept after it was used once. Without it, the font of the phone is used.
const LATER = ["fonts/AnekDevanagari.woff2"];
const NAME = `files-${VERSION}`;
let forgotten = false; // the page asked to delete everything

async function keep() {
  const copy = await caches.open(NAME);
  await Promise.all(FILES.map(async (file) => {
    const response = await fetch(new Request(file, { cache: "no-cache" }));
    if (!response.ok) throw new Error("a file is missing");
    if (!forgotten) await copy.put(file, response);
  }));
}

self.addEventListener("install", (event) => {
  event.waitUntil(keep().catch(async (error) => {
    await caches.delete(NAME); // all or nothing: half a copy could mix two versions
    throw error;
  }).then(async () => {
    // Somebody pressed "Hide this page" while this was loading, or closed it. Then no copy may stay behind.
    const open = await self.clients.matchAll({ type: "window", includeUncontrolled: true });
    if (!open.length) forgotten = true;
    if (!forgotten) return self.skipWaiting();
    await caches.delete(NAME);
    throw new Error("nobody needs this copy"); // so this version is not installed
  }));
});

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    for (const name of await caches.keys()) if (name !== NAME || forgotten) await caches.delete(name);
    if (!forgotten) await self.clients.claim();
  })());
});

self.addEventListener("message", (event) => {
  if (event.data !== "forget") return;
  forgotten = true;
  event.waitUntil(caches.delete(NAME));
});

function fileOf(address) {
  const path = new URL(self.registration.scope).pathname;
  const url = new URL(address);
  if (url.origin !== self.location.origin || !url.pathname.startsWith(path)) return null;
  const name = url.pathname.slice(path.length);
  return name === "" || name === "index.html" ? "./" : name;
}

async function answer(name, request) {
  const kept = await caches.match(name, { cacheName: NAME });
  if (kept) return kept;
  const response = await fetch(request);
  if (response.ok && LATER.includes(name) && !forgotten && (await caches.has(NAME))) {
    await (await caches.open(NAME)).put(name, response.clone());
  }
  return response;
}

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") return; // messages are never touched
  const name = fileOf(event.request.url);
  if (name && (FILES.includes(name) || LATER.includes(name))) event.respondWith(answer(name, event.request));
});
