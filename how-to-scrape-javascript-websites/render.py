"""Route B. Render the page in a headless browser, wait for the products, read them, click Next."""
import csv
import time

from playwright.sync_api import sync_playwright

URL = "https://scraping-demo.netlify.app/app/"
FIELDS = ["sku", "name", "brand", "category", "price", "rating", "stock_text", "url"]
# Ready means: the container is no longer busy AND real cards are inside it.
READY = "#app:not([aria-busy]) #app-grid article.product-card"

# Runs inside the page: turn every product card into a plain object.
READ_CARDS = """cards => cards.map(card => ({
    sku: card.dataset.sku,
    name: card.querySelector('.product-card__title').textContent.trim(),
    brand: card.querySelector('.product-card__brand').textContent.trim(),
    category: card.dataset.category,
    price: Number(card.dataset.price),
    rating: Number(card.querySelector('.product-card__rating').dataset.rating),
    stock_text: card.querySelector('.product-card__stock').textContent.trim(),
    url: card.querySelector('a.product-card__link').getAttribute('href'),
}))"""

started = time.perf_counter()
products = []
with sync_playwright() as p:
    browser = p.chromium.launch()            # headless by default
    page = browser.new_page()
    page.goto(URL)
    print("cards right after goto:", page.locator("article.product-card").count())

    page_number = 1
    while True:
        page.wait_for_selector(READY, timeout=15_000)
        rows = page.locator("#app-grid article.product-card").evaluate_all(READ_CARDS)
        products.extend(rows)
        print(f"page {page_number}: {len(rows)} cards | {page.locator('#app-status').inner_text()}")

        next_button = page.locator("button.app-pager__next")
        if next_button.is_disabled():
            break
        next_button.click()                  # the app marks itself busy at once, so READY waits for the new cards
        page_number += 1
    browser.close()

with open("products_rendered.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(products)

unique = len({row["sku"] for row in products})
print(f"{len(products)} products ({unique} unique) from {page_number} rendered pages, "
      f"{time.perf_counter() - started:.1f} s -> products_rendered.csv")
print("first:", {k: products[0][k] for k in ("sku", "name", "price", "stock_text")})
