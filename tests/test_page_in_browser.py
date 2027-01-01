"""The page in a real Chrome, with the real app behind it. On GitHub a missing Chrome is a failure, not a skip."""

import functools
import os
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

sync_api = pytest.importorskip("playwright.sync_api")

ROAD = "There was a bike accident and he is bleeding a lot"
SIZES = [(320, 568), (360, 740), (390, 844), (768, 1024), (1440, 900), (844, 390)]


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
    # Without the offline copy: route() does not see what a service worker answers. The copy has its own tests below.
    context = browser.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", service_workers="block")
    found = context.new_page()
    problems = []
    found.add_init_script("delete Navigator.prototype.serviceWorker")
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
    sync_api.expect(page.locator("#status")).to_contain_text("could not be loaded")
    assert "112" in page.locator("#status").inner_text() and page.input_value("#message") == ROAD
    assert page.locator(".topics button").first.is_visible()  # the rules did not answer, so the choices are back
    page.click('[data-topic="road_accident"]')
    assert "112" in page.locator(".step .text").inner_text()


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


# --- the choices, with fixed guides from the page itself


@pytest.mark.parametrize("language", ["english", "hindi", "hinglish"])
def test_a_choice_opens_at_once_and_sends_nothing(page, language):
    page.click(f"[data-language={language}]")
    sent = []
    page.on("request", lambda request: sent.append(request.url) if "/v1/" in request.url else None)
    page.click('[data-topic="medical_emergency"]')
    assert page.locator(".sign strong").inner_text() == "1" and "112" in page.locator(".step .text").inner_text()
    assert page.locator(".closer button").count() == 13 and not sent
    page.locator(".closer button").nth(3).click()  # a fit
    assert page.locator(".closer").count() == 0 and page.locator('.contacts a[href="tel:112"]').count() == 1 and not sent


def test_no_after_a_choice_brings_the_breathing_steps(page):
    page.click('[data-topic="road_accident"]')
    page.locator(".question").get_by_role("button", name="No", exact=True).click()
    sync_api.expect(page.locator(".sign .count")).to_have_text(re.compile("/ 6"))


def test_no_keeps_the_steps_if_the_api_fails(page):
    page.route("**/v1/*", lambda route: route.abort())
    page.click('[data-topic="medical_emergency"]')
    page.locator(".question").get_by_role("button", name="No", exact=True).click()
    sync_api.expect(page.locator("#status")).to_contain_text("call 112 now")
    page.get_by_role("button", name="See all steps").click()
    assert "breathing" in page.locator(".steps").inner_text() and page.locator('.contacts a[href="tel:112"]').is_visible()


def test_a_message_after_a_choice_keeps_its_meaning(page):
    page.click('[data-topic="hurt_myself"]')
    assert page.locator(".step").count() == 4 and page.locator(".scene").count() == 0 and page.locator('.contacts a[href="tel:14416"]').count() == 1
    with page.expect_request("**/v1/chat") as sent:
        ask(page, "I feel so tired")
    assert sent.value.post_data_json["message"] == "Thoughts of hurting myself. I feel so tired"
    sync_api.expect(page.locator("#said")).to_have_text("You: Thoughts of hurting myself. I feel so tired")
    assert page.locator('.contacts a[href="tel:14416"]').count() == 1


# Found by a hostile review on 1 January 2027.


@pytest.mark.parametrize("choice, message", [("Asthma attack", "he is 8 years old"), ("Asthma attack", "Yes"), ("Asthma attack", "she cannot find her inhaler")])
def test_more_details_never_lower_the_urgency_of_a_choice(page, choice, message):
    page.click('[data-topic="medical_emergency"]')
    page.locator(".closer").get_by_role("button", name=choice).click()
    before = page.locator(".step .text").inner_text()
    for text in (message, "ok"):
        ask(page, text)
        sync_api.expect(page.locator("#said")).to_contain_text(text)
        sync_api.expect(page.locator("#send")).to_be_enabled()
        assert "critical" in page.locator("body").get_attribute("class") and page.locator(".step .text").first.inner_text() == before
        assert "112" in before and page.locator('.contacts a[href="tel:112"]').count() == 1


@pytest.mark.parametrize("topic, message", [("road_accident", "he is 60"), ("medical_emergency", "he is fine now"), ("violence", "yes"), ("medical_emergency", "I shared my OTP and 20000 rupees are gone")])
def test_a_critical_choice_stays_critical_with_112_in_the_steps(page, topic, message):
    page.click(f'[data-topic="{topic}"]')
    ask(page, message)
    sync_api.expect(page.locator("#send")).to_be_enabled()
    assert "critical" in page.locator("body").get_attribute("class")
    page.get_by_role("button", name="See all steps").click()
    assert "112" in page.locator(".steps").inner_text()


def test_violence_at_home_keeps_its_own_steps_after_another_choice(page):
    page.click('[data-topic="violence"]')
    ask(page, "a man hit me")
    sync_api.expect(page.locator("#send")).to_be_enabled()
    page.fill("#message", "he is my husband, he beats me every day")
    page.click("#send")
    page.wait_for_selector(".quiet #card .side")
    steps = page.locator(".steps").inner_text()
    assert "181" in steps and "112" in steps and "attacker" not in steps and "scene" not in steps


def test_a_late_answer_does_not_delete_the_chat(page):
    ask(page, "I shared my OTP and 20000 is gone")
    deleted = []
    page.on("request", lambda request: deleted.append(request.url) if request.method == "DELETE" else None)
    page.route("**/v1/chat", lambda route: (page.wait_for_timeout(900), route.continue_()))
    page.fill("#message", "my father is not breathing")
    page.click("#send")
    page.evaluate("choose('cyber_fraud')")
    page.wait_for_timeout(1500)
    page.unroute("**/v1/chat")
    ask(page, "20000 rupees are gone")
    page.wait_for_selector(".critical")
    assert not deleted and page.locator(".contacts a").first.get_attribute("href") == "tel:112"


def test_choking_of_a_baby_is_no_abuse(page):
    page.click('[data-topic="medical_emergency"]')
    page.locator(".closer").get_by_role("button", name="Food stuck in the throat").click()
    ask(page, "my baby")
    sync_api.expect(page.locator("#send")).to_be_enabled()
    assert "quiet" not in page.locator("body").get_attribute("class") and "critical" in page.locator("body").get_attribute("class")
    assert page.locator('.contacts a[href="tel:108"]').count() == 1


@pytest.mark.parametrize("chat", ["slow", "fails"])
def test_a_new_danger_replaces_a_guide_that_is_less_urgent(page, chat):
    page.route("**/v1/chat", lambda route: (page.wait_for_timeout(1500), route.abort()) if chat == "slow" else route.fulfill(status=500, body="{}"))
    page.click('[data-topic="cyber_fraud"]')
    page.fill("#message", "my father is not breathing")
    page.click("#send")
    page.wait_for_selector('#card > a[href="tel:112"]', timeout=1400)
    sync_api.expect(page.locator("#status")).to_contain_text("call 112 now")
    assert "1930" not in page.locator("#card").inner_text() and page.locator('#card a[href="tel:112"]').is_visible()


def test_back_after_hide_finds_no_page_of_ours_also_after_the_about_page(page, address):
    page.click("#about-link")
    page.wait_for_url("**/about.html*")
    page.click(".back-home")
    page.click('[data-topic="domestic_violence"]')
    page.click("#hide")
    page.wait_for_url("https://www.google.com/")
    page.evaluate("() => { setTimeout(() => history.back()); }")
    page.wait_for_timeout(700)
    assert not page.url.startswith(address)


def test_hide_closes_the_other_tabs_too(page, address):
    other = page.context.new_page()
    other.goto(f"{address}/about.html")
    page.click("#hide")
    other.wait_for_url("https://www.google.com/")


def test_start_again_deletes_the_session_of_an_answer_that_is_still_on_its_way(page):
    page.route("**/v1/chat", lambda route: (page.wait_for_timeout(500), route.continue_()))
    page.fill("#message", "my husband beats me")
    page.click("#send")
    with page.expect_request(lambda request: request.method == "DELETE"):
        page.click("#again")
    assert page.locator("#said").inner_text() == "" and page.title() == "VeriSahay"


# --- the numbers in every state

TOP = ('.top a[href="tel:112"]', '.top a[href="tel:108"]', '.top a[href="tel:1098"]')


def numbers_are_there(page):
    for number in TOP:
        box = page.locator(number).bounding_box()
        assert box and box["y"] >= 0 and box["y"] + box["height"] <= page.viewport_size["height"] and box["height"] >= 44, number


def test_the_numbers_stay_in_every_state(page):
    numbers_are_there(page)
    page.route("**/v1/chat", lambda route: (page.wait_for_timeout(600), route.abort()))
    page.fill("#message", "hello")
    page.click("#send")
    numbers_are_there(page)  # waiting
    sync_api.expect(page.locator("#status")).to_contain_text("call 112 now")
    numbers_are_there(page)  # an error
    page.unroute("**/v1/chat")
    page.click('[data-topic="domestic_violence"]')
    page.evaluate("scrollTo(0, document.body.scrollHeight)")
    numbers_are_there(page)  # the quiet mode
    page.goto(page.url.split("#")[0] + "about.html")
    page.evaluate("scrollTo(0, document.body.scrollHeight)")
    numbers_are_there(page)


@pytest.mark.parametrize("name", ["", "about.html"])
def test_the_numbers_are_there_without_any_script(browser, address, name):
    context = browser.new_context(java_script_enabled=False, viewport={"width": 360, "height": 640})
    page = context.new_page()
    page.goto(f"{address}/{name}")
    numbers_are_there(page)
    context.close()


# --- the AI: first what is sent, then the question


def with_ai(page):
    page.route("**/v1/health", lambda route: route.fulfill(json={"status": "ok", "ai_available": True}))
    page.reload()
    page.wait_for_selector("#ai")


def sends_ai(page, message):
    with page.expect_request("**/v1/chat") as sent:
        ask(page, message)
    return sent.value.post_data_json.get("allow_ai")


def test_the_ai_needs_an_agreement_after_the_explanation(page):
    with_ai(page)
    page.click("#ai")
    assert "sent to Google" in page.locator("#ai-ask").inner_text()
    assert sends_ai(page, "hello") is None  # opening the explanation is no agreement
    page.click("#ai-no")
    assert page.locator("#ai-ask").is_hidden() and "not saved" in page.locator("#privacy").inner_text()
    page.click("#ai")
    page.click("#ai-yes")
    assert "goes to Google" in page.locator("#privacy").inner_text()
    assert sends_ai(page, "hello") is True
    page.click("#ai")  # now it says "Turn AI off"
    assert sends_ai(page, "hello") is None
    page.click("#ai")
    page.click("#ai-yes")
    page.click("#again")
    assert sends_ai(page, "hello") is None


# --- where am I


@pytest.fixture
def place(browser, address):
    """A page that may ask for the place, and everything that it sent."""
    context = browser.new_context(viewport={"width": 390, "height": 844}, service_workers="block")
    found = context.new_page()
    found.add_init_script("delete Navigator.prototype.serviceWorker")
    found.sent = []
    found.on("request", lambda request: found.sent.append(f"{request.url} {request.post_data}"))
    found.goto(address)
    yield found
    context.close()


def test_the_place_is_shown_and_never_sent(place):
    place.context.grant_permissions(["geolocation"])
    place.context.set_geolocation({"latitude": 12.345678, "longitude": 76.543219, "accuracy": 18})
    assert place.locator("#place-found").inner_text() == ""
    place.click("#place-ask")
    sync_api.expect(place.locator(".coordinates")).to_have_text("12.34568, 76.54322")
    assert "18 m" in place.locator("#place-found").inner_text()
    link = place.get_by_role("link", name="Open the map")
    assert link.get_attribute("href") == "https://www.google.com/maps?q=12.34568,76.54322" and link.get_attribute("rel") == "noopener noreferrer"
    ask(place, ROAD)
    assert not [line for line in place.sent if "12.34" in line or "76.54" in line]
    place.click("#again")
    assert place.locator("#place-found").inner_text() == ""


def test_a_rough_place_says_so(place):
    place.context.grant_permissions(["geolocation"])
    place.context.set_geolocation({"latitude": 12.3, "longitude": 76.5, "accuracy": 2400})
    place.click("#place-ask")
    sync_api.expect(place.locator("#place-status")).to_contain_text("only a rough place")
    assert "2.4 km" in place.locator("#place-found").inner_text()


@pytest.mark.parametrize("code, words", [(1, "did not allow it"), (2, "could not be found"), (3, "could not be found")])
def test_without_a_place_it_says_what_else_to_say(place, code, words):
    place.evaluate("(code) => { navigator.geolocation.getCurrentPosition = (_, no) => no({ code }); }", code)
    place.click("#place-ask")
    status = place.locator("#place-status").inner_text()
    assert words in status and "landmark" in status and place.locator("#place-ask").is_enabled()


def test_a_late_place_does_not_come_back_after_start_again(place):
    place.evaluate("() => { navigator.geolocation.getCurrentPosition = (yes) => { window.late = yes; }; }")
    place.click('[data-topic="road_accident"]')
    place.click("#place-ask")
    place.click("#again")
    place.evaluate("late({ coords: { latitude: 1, longitude: 2, accuracy: 3 } })")
    assert place.locator("#place-found").inner_text() == ""


def test_the_quiet_mode_shows_the_place_only_if_the_person_asks(place):
    place.click('[data-topic="domestic_violence"]')
    assert place.locator("#place").is_hidden()
    place.click("#place-quiet")
    assert place.locator("#place-ask").is_visible() and place.locator("#place-found").inner_text() == ""


# --- without internet


@pytest.fixture
def visited(browser, address):
    """A page that was opened once, with its offline copy ready."""
    context = browser.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    context.route("https://www.google.com/**", lambda route: route.fulfill(body="another website"))
    found = context.new_page()
    found.goto(address)
    found.evaluate("async () => { while (!navigator.serviceWorker.controller) await new Promise((next) => setTimeout(next, 50)); }")
    yield found
    context.close()


@pytest.fixture(scope="module")
def slow_worker():
    """The files of the page from a server that waits before it sends sw.js, as on a slow phone."""
    servers = {}

    def start(delay):
        if delay not in servers:
            handler = type("Handler", (SimpleHTTPRequestHandler,), {
                "do_GET": lambda self: (time.sleep(delay) if "sw.js" in self.path else None, SimpleHTTPRequestHandler.do_GET(self)),
                "log_message": lambda *_: None,
            })
            servers[delay] = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(handler, directory=str(Path(__file__).parent.parent / "web")))
            threading.Thread(target=servers[delay].serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{servers[delay].server_port}"

    yield start
    for server in servers.values():
        server.shutdown()


COPIES = """async () => {
  const files = [];
  for (const name of await caches.keys()) for (const request of await (await caches.open(name)).keys()) files.push(new URL(request.url).pathname);
  return files;
}"""


def test_everything_opens_without_internet_after_one_visit(visited, address):
    visited.context.set_offline(True)
    visited.goto(address)
    assert "no internet" in visited.locator("#status").inner_text()
    numbers_are_there(visited)
    visited.goto(f"{address}/about.html")
    assert visited.locator("#lines li").count() == 11
    visited.goto(address)
    for topic in ("road_accident", "medical_emergency", "violence", "cyber_fraud", "hurt_myself", "domestic_violence"):  # the last one deletes the copy
        visited.click(f'[data-topic="{topic}"]')
        assert visited.locator(".step").count() and visited.locator('.contacts a[href="tel:112"]').count() == 1
        for picture in visited.locator(".scene").all():
            picture.evaluate("(image) => image.decode()")  # fails if the picture is missing
        visited.click("#again")


def test_a_message_without_internet_names_112_and_shows_the_choices(visited, address):
    visited.context.set_offline(True)
    visited.goto(address)
    visited.fill("#message", ROAD)
    visited.click("#send")
    sync_api.expect(visited.locator("#status")).to_contain_text("no internet")
    assert "112" in visited.locator("#status").inner_text()
    assert visited.locator(".topics button").count() == 6 and visited.locator(".topics button").first.is_visible()
    assert visited.input_value("#message") == ROAD


def test_no_message_and_no_answer_is_in_the_offline_copy(visited):
    ask(visited, ROAD)
    files = visited.evaluate(COPIES)
    assert "/guides.js" in files and not [name for name in files if "v1" in name]


@pytest.mark.parametrize("way", ["choice", "message", "hide"])
def test_the_quiet_mode_and_hide_delete_the_offline_copy(visited, address, way):
    assert visited.evaluate(COPIES)
    if way == "choice":
        visited.click('[data-topic="domestic_violence"]')
    elif way == "message":
        ask(visited, "My husband beats me")
    else:
        visited.click("#hide")
        visited.wait_for_url("https://www.google.com/")
        visited.route(f"{address}/look", lambda route: route.fulfill(body="empty", content_type="text/html"))
        visited.goto(f"{address}/look")
    visited.wait_for_timeout(500)
    assert visited.evaluate(COPIES) == []
    assert visited.evaluate("async () => (await navigator.serviceWorker.getRegistrations()).length") == 0


@pytest.mark.parametrize("delay", [0.1, 0.5, 1.2])
def test_hide_leaves_no_copy_if_the_copy_was_still_loading(browser, slow_worker, delay):
    context = browser.new_context()
    context.route("https://www.google.com/**", lambda route: route.fulfill(body="another website"))
    page = context.new_page()
    page.goto(slow_worker(delay))
    page.wait_for_timeout(50)
    page.click("#hide")
    page.wait_for_url("https://www.google.com/")
    page.wait_for_timeout(int(delay * 1000) + 1500)
    page.goto(slow_worker(delay) + "/style.css")
    assert page.evaluate(COPIES) == []
    context.close()


# --- language, colours and size


def test_the_choices_of_the_person_go_to_the_other_page(page):
    page.click("[data-language=hindi]")
    page.click("#night")
    page.click("#size")
    page.click("#about-link")
    page.wait_for_url("**/about.html*")
    assert page.locator("h1").inner_text() == "VeriSahay के बारे में"
    assert page.evaluate("({ ...document.documentElement.dataset })") == {"colours": "night", "size": "large"}
    page.click(".back-home")
    page.wait_for_selector("#message")
    assert page.locator("h1").inner_text() == "क्या हुआ?" and page.get_attribute("html", "lang") == "hi"


def test_the_about_page_changes_its_language(page, address):
    page.goto(f"{address}/about.html")
    for language, words in (("hindi", "यह क्या नहीं कर सकता"), ("hinglish", "Yeh kya nahin kar sakta"), ("english", "What it cannot do")):
        page.click(f"[data-language={language}]")
        assert page.locator("h2").first.inner_text() == words
        assert page.get_attribute(f"[data-language={language}]", "aria-pressed") == "true"


def test_the_button_for_colours_shows_a_sun_at_night(page):
    assert page.locator(".moon").is_visible() and page.locator(".sun").is_hidden()
    page.click("#night")
    assert page.locator(".sun").is_visible() and page.locator(".moon").is_hidden() and page.get_attribute("#night", "aria-label") == "Day colours"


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
    context = browser.new_context(color_scheme=colours, reduced_motion="reduce", service_workers="block")
    page = context.new_page()
    bad = []
    messages = [None, "about", "[medical_emergency]", "[hurt_myself]", "place", "ai", "failed", ROAD, "My husband beats me", "I shared my OTP and 20000 rupees are gone", "My father is choking on food and cannot speak"]
    for message in messages:
        page.unroute_all()
        if message == "ai":
            page.route("**/v1/health", lambda route: route.fulfill(json={"status": "ok", "ai_available": True}))
        page.goto(f"{address}/about.html" if message == "about" else address)
        page.click(f"[data-language={language}]")
        if message == "failed":
            page.route("**/v1/*", lambda route: route.abort())
            page.fill("#message", ROAD)
            page.click("#send")
            page.wait_for_selector(".answering .topics", state="visible")
        elif message == "place":
            page.evaluate("showPlace({ coords: { latitude: -12.345678, longitude: 176.543219, accuracy: 2400 } })")
        elif message == "ai":
            page.click("#ai")
        elif message and message.startswith("["):
            page.click(f'[data-topic="{message[1:-1]}"]')
        elif message and message != "about":
            ask(page, message)
        for larger in range(3):
            for width, height in SIZES:
                page.set_viewport_size({"width": width, "height": height})
                bad += [f"{width} size {larger} {message}: {found}" for found in page.evaluate(LOOK)]
            page.click("#size")
    context.close()
    assert not bad, "\n".join(sorted(set(re.sub(r"\s+", " ", line) for line in bad))[:20])
