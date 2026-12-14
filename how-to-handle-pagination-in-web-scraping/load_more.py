"""Load more button: /new-arrivals/ shows 12 products, the button fetches 12 more.

Two ways to get all of them:
  python load_more.py            follow the JSON the button calls (no browser)
  python load_more.py --browser  click the button in a real browser

Stop condition (JSON): "next" is null.
Stop condition (browser): the button is gone from the page.
"""
import os
import sys

from common import BASE, MAX_PAGES, card_row, get, report, soup_of

PAGE = "/new-arrivals/"


def scrape_json():
    soup = soup_of(get(PAGE))
    rows = [card_row(card) for card in soup.select("#product-list article.product-card")]
    expected = int(soup.select_one("#load-more-status")["data-total"])
    button = soup.select_one("button#load-more")
    next_url, pages = (button["data-next"] if button else None), 1
    while next_url and pages < MAX_PAGES:
        data = get(next_url).json()
        rows += [{"sku": i["sku"], "name": i["name"], "price": i["price"]} for i in data["items"]]
        next_url = data["next"]
        pages += 1
    return pages, rows, expected


def scrape_browser():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(channel=os.environ.get("PW_CHANNEL"))
        page = browser.new_page()
        page.goto(BASE + PAGE)
        cards = page.locator("#product-list article.product-card")
        clicks = 0
        while page.locator("button#load-more").count() and clicks < MAX_PAGES:
            before = cards.count()
            page.click("button#load-more")
            # Wait for the new cards, not for a fixed number of seconds.
            page.wait_for_function(
                "n => document.querySelectorAll('#product-list article.product-card').length > n",
                arg=before)
            clicks += 1
        rows = [{"sku": c.get_attribute("data-sku"),
                 "name": c.locator(".product-card__title").inner_text(),
                 "price": float(c.get_attribute("data-price"))} for c in cards.all()]
        expected = int(page.get_attribute("#load-more-status", "data-total"))
        browser.close()
    return clicks + 1, rows, expected


if __name__ == "__main__":
    browser_mode = "--browser" in sys.argv
    pages, rows, expected = scrape_browser() if browser_mode else scrape_json()
    report("load more (browser)" if browser_mode else "load more (JSON)", pages, rows, "sku", expected)
