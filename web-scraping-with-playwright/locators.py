"""Locators and auto-waiting on the JavaScript-drawn listing.

Shows that a locator waits for its element, that a locator matching many
elements refuses single-element actions, and two ways to read a whole list.
"""
import time

from playwright.sync_api import Error, sync_playwright

URL = "https://scraping-demo.netlify.app/app/"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()

    # 1. Auto-waiting: no wait call, yet the text arrives once the page has drawn it.
    page.goto(URL)
    started = time.perf_counter()
    status = page.locator("#app-status").inner_text()
    print(f"status after {time.perf_counter() - started:.2f} s: {status}")

    # 2. Strictness: a locator that matches 12 elements will not guess which one you mean.
    titles = page.locator(".product-card__title")
    try:
        titles.inner_text()
    except Error as error:
        print(error.message.splitlines()[0])
    print("count:", titles.count(), "| first:", titles.first.inner_text(), "| last:", titles.nth(11).inner_text())

    # 3. Narrowing: by text, by a child, by role.
    cards = page.locator("#app-grid article.product-card")
    studio = cards.filter(has_text="Studio")
    print("cards with 'Studio':", studio.count())
    low_stock = cards.filter(has=page.locator(".product-card__stock", has_text="Only"))
    print("cards low on stock:", low_stock.count())
    print("next button enabled:", page.get_by_role("button", name="Next").is_enabled())

    # 4. A whole list: one call per card, or one call for all cards.
    started = time.perf_counter()
    slow = [{"sku": c.get_attribute("data-sku"),
             "name": c.locator(".product-card__title").inner_text(),
             "price": c.get_attribute("data-price")} for c in cards.all()]
    loop_ms = (time.perf_counter() - started) * 1000
    started = time.perf_counter()
    fast = cards.evaluate_all("""cards => cards.map(card => ({
        sku: card.dataset.sku,
        name: card.querySelector('.product-card__title').innerText,
        price: card.dataset.price,
    }))""")
    batch_ms = (time.perf_counter() - started) * 1000
    print(f"loop: {len(slow)} rows in {loop_ms:.0f} ms | evaluate_all: {len(fast)} rows in {batch_ms:.0f} ms | same data: {slow == fast}")

    # 5. A locator that never matches fails after the timeout, with a readable error.
    try:
        page.locator(".product-card__title--missing").inner_text(timeout=2000)
    except Error as error:
        print(error.message.splitlines()[0])
    browser.close()
