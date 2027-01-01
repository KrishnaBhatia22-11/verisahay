"""The page in a real Chrome, with the real app behind it. On GitHub a missing Chrome is a failure, not a skip."""

import os
import re
import socket
import subprocess
import sys
import time
import urllib.request

import pytest

sync_api = pytest.importorskip("playwright.sync_api")

ROAD = "There was a bike accident and he is bleeding a lot"
SIZES = [(320, 568), (360, 740), (768, 1024), (1440, 900), (844, 390)]


@pytest.fixture(scope="module")
def address():
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        port = free.getsockname()[1]
    env = {**os.environ, "SERVE_PAGE": "1", "REQUESTS_PER_MINUTE": "5000"}
    command = [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port), "--log-level", "critical"]
    server = subprocess.Popen(command, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen(f"{url}/v1/health", timeout=2).close()
                break
            except OSError:
                time.sleep(0.5)
        else:
            pytest.fail("the app did not start")
        yield url
    finally:
        server.terminate()
        server.wait(10)


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as tool:
        try:
            found = tool.chromium.launch(channel="chrome")
        except sync_api.Error:
            if os.environ.get("CI"):
                raise
            pytest.skip("Chrome is not installed on this computer")
        yield found
        found.close()


@pytest.fixture
def page(browser, address):
    context = browser.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    found = context.new_page()
    problems = []
    found.on("pageerror", lambda error: problems.append(str(error)))
    found.on("request", lambda request: problems.append(request.url) if not request.url.startswith((address, "https://www.google.com/")) else None)
    context.route("https://www.google.com/**", lambda route: route.fulfill(body="another website"))
    found.goto(address)
    yield found
    context.close()
    assert not problems  # no error in the script, and nothing was loaded from another server


def ask(page, message):
    page.fill("#message", message)
    page.click("#send")
    page.wait_for_selector(".side")


def test_danger_shows_one_step_at_a_time(page):
    ask(page, ROAD)
    assert page.locator(".step").count() == 1 and page.locator(".back").is_disabled()
    assert "112" in page.locator(".step .text").inner_text()
    page.click(".next")
    page.click(".next")
    assert page.locator(".sign strong").inner_text() == "3" and "press" in page.locator(".step .text").inner_text().lower()
    page.click(".next")
    assert page.locator(".next").is_disabled()
    page.click(".back")
    assert page.locator(".sign strong").inner_text() == "3"
    page.get_by_role("button", name="See all steps").click()
    assert page.locator(".step").count() == 4
    page.get_by_role("button", name="One step at a time").click()
    assert page.locator(".sign strong").inner_text() == "3"


def test_the_question_about_breathing_is_there_at_once_and_no_changes_the_steps(page):
    ask(page, ROAD)
    assert page.locator(".question h3").inner_text() == "Is the person awake and breathing?"
    page.locator(".question").get_by_role("button", name="No", exact=True).click()
    sync_api.expect(page.locator(".sign .count")).to_have_text(re.compile("/ 6"))
    page.click(".next")
    page.click(".next")
    assert "breathing" in page.locator(".step .text").inner_text()


def test_less_than_danger_shows_all_steps(page):
    ask(page, "I shared my OTP and 20000 rupees are gone")
    assert page.locator(".step").count() == 4 and page.locator('.step a[href="tel:1930"]').count() == 1


def test_violence_at_home_is_quiet(page):
    ask(page, "My husband beats me")
    assert page.title() == "Home" and "quiet" in page.locator("body").get_attribute("class")
    assert page.locator(".step").count() > 1
    assert page.locator(".scene").count() == page.locator(".listen").count() == 0
    page.evaluate("scrollTo(0, document.body.scrollHeight)")
    assert page.locator("#hide").bounding_box()["y"] < 40  # still on the screen at the end of the page
    page.keyboard.press("Escape")
    page.wait_for_url("https://www.google.com/")
    page.go_back()
    assert "beats" not in page.locator("body").inner_text()


def test_the_breathing_steps_have_no_pictures_in_the_quiet_mode(page):
    ask(page, "my husband hit my mother and she is not breathing")
    assert "quiet" in page.locator("body").get_attribute("class")
    assert "breath" in page.locator(".steps").inner_text().lower() and page.locator(".scene").count() == 0


def test_why_this_step_shows_a_reason_and_the_source(page):
    ask(page, ROAD)
    page.click(".next")
    page.click(".next")
    page.click(".why summary")
    assert "stop the bleeding" in page.locator(".why p").inner_text()
    assert page.locator(".why a").first.get_attribute("href").startswith("https://")


def test_triage_shows_112_while_chat_is_slow(page):
    page.route("**/v1/chat", lambda route: (page.wait_for_timeout(1500), route.continue_()))
    page.fill("#message", ROAD)
    page.click("#send")
    page.wait_for_selector('#card a[href="tel:112"]', timeout=1400)
    page.wait_for_selector(".side")


@pytest.mark.parametrize("answer", ["error", "text", "empty", "offline"])
def test_a_broken_answer_names_112_and_keeps_the_message(page, answer):
    replies = {"error": {"status": 500, "body": "{}"}, "text": {"status": 200, "body": "<b>no</b>"}, "empty": {"status": 200, "body": "{}", "content_type": "application/json"}}
    page.route("**/v1/*", lambda route: route.abort() if answer == "offline" else route.fulfill(**replies[answer]))
    page.fill("#message", ROAD)
    page.click("#send")
    sync_api.expect(page.locator("#status")).to_contain_text("could not answer")
    assert "112" in page.locator("#status").inner_text() and page.input_value("#message") == ROAD


def test_typed_html_stays_text_and_a_long_text_is_not_cut(page):
    ask(page, "<img src=x onerror=alert(1)> there was a bike accident")
    assert page.locator("#said img").count() == 0 and "<img" in page.locator("#said").inner_text()
    page.fill("#message", "a" * 2001)
    page.click("#send")
    assert "2000" in page.locator("#status").inner_text() and len(page.input_value("#message")) == 2001


def test_the_ai_choice_is_hidden_without_an_ai(page):
    page.wait_for_load_state("networkidle")
    assert page.locator("#ai-choice").is_hidden()


def test_everything_works_with_the_keyboard(page):
    page.focus("#message")
    page.keyboard.type(ROAD)
    page.keyboard.press("Enter")
    page.wait_for_selector(".side")
    for _ in range(30):
        page.keyboard.press("Tab")
        if page.evaluate("document.activeElement.classList.contains('next')"):
            break
    page.keyboard.press("Enter")
    assert page.locator(".sign strong").inner_text() == "2"


# Text that runs out of its box, small buttons, weak contrast, sideways scrolling and the place of 112.
LOOK = """() => {
  const bad = [];
  if (document.documentElement.scrollWidth > innerWidth) bad.push("scrolls sideways");
  const call = document.querySelector('.top a[href="tel:112"]').getBoundingClientRect();
  if (call.top < 0 || call.bottom > innerHeight || call.width < 100) bad.push("112 is not on the screen");
  const numbers = (text) => text.match(/[\\d.]+/g).map(Number);
  const light = (rgb) => rgb.slice(0, 3).map((v) => (v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4).reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
  for (const item of document.querySelectorAll("body *")) {
    if (!item.checkVisibility() || item.closest("svg, .visually-hidden, :disabled")) continue;
    const box = item.getBoundingClientRect(), style = getComputedStyle(item);
    const name = item.tagName + "." + item.className + " " + item.textContent.slice(0, 30);
    if (item.matches("button, a, summary") && (box.height < 43.5 || box.width < 43.5)) bad.push("small: " + name);
    if (item.scrollWidth > item.clientWidth + 2 && item.clientWidth && style.display !== "inline") bad.push("cut: " + name);
    if (![...item.childNodes].some((node) => node.nodeType === 3 && node.textContent.trim())) continue;
    if (parseFloat(style.fontSize) < 16) bad.push("small text: " + name);
    let back = item;
    while (back && numbers(getComputedStyle(back).backgroundColor)[3] === 0) back = back.parentElement;
    const two = [light(numbers(style.color)), light(numbers(getComputedStyle(back || document.body).backgroundColor))].sort((a, b) => b - a);
    if ((two[0] + 0.05) / (two[1] + 0.05) < 4.5) bad.push("contrast: " + name);
  }
  return bad;
}"""


@pytest.mark.parametrize("language", ["english", "hindi", "hinglish"])
@pytest.mark.parametrize("colours", ["light", "dark"])
def test_it_looks_right_on_every_screen(browser, address, language, colours):
    context = browser.new_context(color_scheme=colours, reduced_motion="reduce")
    page = context.new_page()
    bad = []
    messages = [None, ROAD, "My husband beats me", "I shared my OTP and 20000 rupees are gone", "My father is choking on food and cannot speak"]
    for message in messages:
        page.goto(address)
        page.click(f"[data-language={language}]")
        if message:
            ask(page, message)
        for larger in range(3):
            for width, height in SIZES:
                page.set_viewport_size({"width": width, "height": height})
                bad += [f"{width} size {larger} {message}: {found}" for found in page.evaluate(LOOK)]
            page.click("#size")
    context.close()
    assert not bad, "\n".join(sorted(set(re.sub(r"\s+", " ", line) for line in bad))[:20])
