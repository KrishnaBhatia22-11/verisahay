"use strict";

// "Where am I?" Only after a tap and with the permission of the browser. The place is shown and forgotten:
// it is never stored and never sent to VeriSahay. It leaves the page only if the person copies it or opens the map.

const ROUGH = 100; // metres. A larger circle is no address
const PLACE_TIMEOUT_MS = 20000;
let placeTurn = 0; // a late answer after "Start again" or "Hide" is ignored

function clearPlace() {
  placeTurn += 1;
  byId("place-found").replaceChildren();
  byId("place-ask").disabled = false;
  sayPlace("");
}

function sayPlace(key) {
  const line = byId("place-status");
  line.textContent = key ? t(key) : "";
  if (key) line.dataset.t = key;
  else delete line.dataset.t;
}

const distance = (metres) => (metres < 1000 ? `${Math.ceil(metres)} m` : `${(metres / 1000).toFixed(1)} km`);

function showPlace({ coords }) {
  const { latitude, longitude, accuracy } = coords;
  if (![latitude, longitude, accuracy].every(Number.isFinite)) return sayPlace("place_unknown");
  const numbers = `${latitude.toFixed(5)}, ${longitude.toFixed(5)}`;
  const map = `https://www.google.com/maps?q=${latitude.toFixed(5)},${longitude.toFixed(5)}`;
  const parent = byId("place-found");
  const at = new Date().toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
  parent.replaceChildren();
  add(parent, "p", numbers, "coordinates").translate = false;
  const how = add(parent, "p");
  add(how, "span", t("place_accuracy")).dataset.t = "place_accuracy";
  add(how, "span", ` ${distance(accuracy)} (${at})`);
  const row = add(parent, "div", "", "choices-row");
  addButton(row, t("place_copy"), "", () => copyPlace(`${numbers} ${map}`)).dataset.t = "place_copy";
  const link = add(row, "a", t("place_map"), "as-button");
  link.dataset.t = "place_map";
  link.href = map;
  link.target = "_blank";
  link.rel = "noopener noreferrer";
  add(parent, "p", t("place_map_note"), "small").dataset.t = "place_map_note";
  sayPlace(accuracy > ROUGH ? "place_rough" : "place_landmark");
}

async function copyPlace(text) {
  try {
    await navigator.clipboard.writeText(text);
    sayPlace("place_copied");
  } catch {
    getSelection().selectAllChildren(document.querySelector(".coordinates")); // then the person can copy it
    sayPlace("place_not_copied");
  }
}

function askForPlace() {
  clearPlace();
  if (!window.isSecureContext || !navigator.geolocation) return sayPlace("place_unknown");
  const mine = placeTurn;
  const done = (action) => (found) => {
    if (mine !== placeTurn) return;
    byId("place-ask").disabled = false;
    action(found);
  };
  byId("place-ask").disabled = true;
  sayPlace("place_wait");
  navigator.geolocation.getCurrentPosition(
    done(showPlace),
    done((error) => sayPlace(error.code === 1 ? "place_refused" : "place_unknown")),
    { enableHighAccuracy: true, timeout: PLACE_TIMEOUT_MS, maximumAge: 0 },
  );
}

byId("place-ask").addEventListener("click", askForPlace);
byId("place-quiet").addEventListener("click", () => {
  document.body.classList.add("place-wanted");
  byId("place-ask").focus();
});
beforeHiding.push(clearPlace);
