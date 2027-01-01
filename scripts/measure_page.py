"""Measure how long the page takes on a slow phone, in the Chrome of this computer.

    python -m scripts.measure_page ADDRESS    for example http://127.0.0.1:8000, started with SERVE_PAGE=1

Chrome slows itself down: 1.6 Mbit/s with 150 ms of delay, and a processor that is 4 times slower. A real phone gives other numbers.
"""

import statistics
import sys

from playwright.sync_api import Browser, Page, sync_playwright

ROUNDS = 5
NETWORK = {"offline": False, "latency": 150, "downloadThroughput": 1_600_000 / 8, "uploadThroughput": 750_000 / 8}
PAINT = "performance.getEntriesByName('first-contentful-paint')[0].startTime"
COPY_READY = "async () => { while (!navigator.serviceWorker.controller) await new Promise((next) => setTimeout(next, 50)); }"


def _slow(page: Page) -> dict:
    """Slow the page down and count what comes over the network."""
    counted = {"bytes": 0}
    tool = page.context.new_cdp_session(page)
    tool.send("Network.enable")
    tool.send("Network.emulateNetworkConditions", NETWORK)
    tool.send("Emulation.setCPUThrottlingRate", {"rate": 4})
    tool.on("Network.loadingFinished", lambda event: counted.update(bytes=counted["bytes"] + event["encodedDataLength"]))
    return counted


def one_round(browser: Browser, address: str, language: str) -> dict[str, float]:
    context = browser.new_context(viewport={"width": 390, "height": 844}, locale="hi-IN" if language == "hindi" else "en-IN")
    page = context.new_page()
    counted = _slow(page)
    page.goto(address, wait_until="load")
    found = {"first text (ms)": page.evaluate(PAINT), "everything loaded (ms)": page.evaluate("performance.timing.loadEventEnd - performance.timing.navigationStart"), "size (KB)": counted["bytes"] / 1024}
    page.evaluate(COPY_READY)  # the offline copy is loaded by the worker, which Chrome does not slow down. So it is not measured
    page.reload(wait_until="load")
    found["second visit, first text (ms)"] = page.evaluate(PAINT)
    found["tap to steps (ms)"] = page.evaluate("""async () => {
        const start = performance.now();
        document.querySelector('[data-topic="road_accident"]').click();
        await new Promise((next) => requestAnimationFrame(() => setTimeout(next)));
        return performance.now() - start;
    }""")
    context.close()
    return found


def main(arguments: list[str]) -> int:
    if len(arguments) != 1:
        print(__doc__)
        return 2
    with sync_playwright() as tool:
        browser = tool.chromium.launch(channel="chrome")
        for language in ("english", "hindi"):
            rounds = [one_round(browser, arguments[0], language) for _ in range(ROUNDS)]
            print(language, *(f"  {name}: {statistics.median(found[name] for found in rounds):.0f}" for name in rounds[0]), sep="\n")
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
