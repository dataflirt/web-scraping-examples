"""Infinite scroll: /bestsellers/ loads 12 more products when you reach the bottom.

Two ways to get all of them:
  python infinite_scroll.py            follow the JSON the page calls (no browser)
  python infinite_scroll.py --browser  scroll in a real browser

Stop condition (JSON): "next" is null.
Stop condition (browser): the page marks the end, or a scroll adds no new cards.
"""
import os
import sys

from common import BASE, MAX_PAGES, card_row, get, report, soup_of

PAGE = "/bestsellers/"


def scrape_json():
    soup = soup_of(get(PAGE))
    rows = [card_row(card) for card in soup.select("#product-list article.product-card")]
    sentinel = soup.select_one("#scroll-sentinel")
    next_url, pages, expected = sentinel.get("data-next"), 1, None
    while next_url and pages < MAX_PAGES:
        data = get(next_url).json()
        rows += [{"sku": i["sku"], "name": i["name"], "price": i["price"]} for i in data["items"]]
        expected = data["total"]
        next_url = data["next"]
        pages += 1
    return pages, rows, expected


def scrape_browser():
    from playwright.sync_api import TimeoutError as PlaywrightTimeout
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(channel=os.environ.get("PW_CHANNEL"))
        page = browser.new_page()
        page.goto(BASE + PAGE)
        cards = page.locator("#product-list article.product-card")
        scrolls = 0
        while scrolls < MAX_PAGES:
            if page.locator("#scroll-status.scroll-status--end").count():
                break                                   # the page says: no more
            before = cards.count()
            page.locator("#scroll-sentinel").scroll_into_view_if_needed()
            page.mouse.wheel(0, 2000)
            try:
                page.wait_for_function(
                    "n => document.querySelectorAll('#product-list article.product-card').length > n"
                    " || document.querySelector('#scroll-status.scroll-status--end')",
                    arg=before, timeout=10000)
            except PlaywrightTimeout:
                break                                   # nothing new arrived
            scrolls += 1
        rows = [{"sku": c.get_attribute("data-sku"),
                 "name": c.locator(".product-card__title").inner_text(),
                 "price": float(c.get_attribute("data-price"))} for c in cards.all()]
        browser.close()
    return scrolls + 1, rows, len(rows)


if __name__ == "__main__":
    browser_mode = "--browser" in sys.argv
    pages, rows, expected = scrape_browser() if browser_mode else scrape_json()
    report("infinite scroll (browser)" if browser_mode else "infinite scroll (JSON)", pages, rows, "sku", expected)
