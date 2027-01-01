"use strict";

// The About page: the texts are in the HTML and in about-texts.js, the lists come from guides.js and steps.js.

function drawLines() {
  const list = byId("lines");
  list.replaceChildren();
  for (const [number, name, source, checked] of ALL_HELPLINES) {
    const item = add(list, "li");
    const link = add(item, "a", "", "number-link");
    link.href = `tel:${number}`;
    add(link, "strong", number);
    add(link, "span", ` ${HELPLINES[language][name] || name}`);
    addSource(item, source);
    add(item, "span", `${t("checked")} ${checked}`, "small");
  }
}

for (const [name, address] of Object.values(SOURCES)) {
  const item = add(byId("sources"), "li");
  addSource(item, address, `${name}: ${address.replace(/^https:\/\/(www\.)?/, "")}`);
}
afterLanguage.push(drawLines);
startPage();
keepOfflineCopy();
