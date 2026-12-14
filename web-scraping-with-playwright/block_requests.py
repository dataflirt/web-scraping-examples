"""Routes: watch every request a page makes, then block the ones a scraper does not need.

Loads one category page twice, without and with a route that aborts images,
fonts and media, and prints what each load requested.
"""
import time
from collections import Counter

from playwright.sync_api import sync_playwright

URL = "https://scraping-demo.netlify.app/bestsellers/"
SKIP = {"image", "font", "media"}


def skip_heavy(route):
    if route.request.resource_type in SKIP:
        route.abort()
    else:
        route.continue_()


def load(browser, block):
    context = browser.new_context()               # a fresh context: empty cache, no cookies
    page = context.new_page()
    finished, failed = Counter(), Counter()
    page.on("requestfinished", lambda request: finished.update([request.resource_type]))
    page.on("requestfailed", lambda request: failed.update([request.resource_type]))
    if block:
        page.route("**/*", skip_heavy)
    started = time.perf_counter()
    page.goto(URL)
    page.locator("#scroll-sentinel").scroll_into_view_if_needed()
    page.locator("#product-list article.product-card").nth(23).wait_for()   # second batch drawn
    seconds = time.perf_counter() - started
    page.wait_for_load_state("networkidle")       # let lazy images finish so the counts are complete
    cards = page.locator("#product-list article.product-card").count()
    context.close()
    return dict(finished), dict(failed), cards, seconds


with sync_playwright() as p:
    browser = p.chromium.launch()
    for block in (False, True):
        finished, failed, cards, seconds = load(browser, block)
        print("blocking" if block else "no route",
              "| loaded:", finished, "| aborted:", failed, "| cards:", cards, f"| {seconds:.2f} s")
    browser.close()
