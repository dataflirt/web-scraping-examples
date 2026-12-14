"""A first Playwright scraper: open a JavaScript-drawn listing and read its product cards.

The page is https://scraping-demo.netlify.app/app/ on Brambleport, a fictional
store that DataFlirt hosts for scraping practice. Its raw HTML has no products.
"""
from playwright.sync_api import sync_playwright

URL = "https://scraping-demo.netlify.app/app/"

with sync_playwright() as p:
    browser = p.chromium.launch()                 # headless by default
    page = browser.new_page()
    page.goto(URL)
    cards = page.locator("#app-grid article.product-card")
    cards.first.wait_for()                        # waits until the first card is drawn
    products = []
    for card in cards.all():
        products.append({
            "sku": card.get_attribute("data-sku"),
            "name": card.locator(".product-card__title").inner_text(),
            "price": float(card.get_attribute("data-price")),
        })
    browser.close()

print(len(products), "products")
print(products[0])
