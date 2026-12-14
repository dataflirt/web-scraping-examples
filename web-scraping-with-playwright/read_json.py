"""Read the JSON a page fetches, and page through it by clicking Next.

The listing at /app/ draws itself from /api/products. expect_response() hands
that response to the script, so no card needs parsing.
"""
from playwright.sync_api import sync_playwright

URL = "https://scraping-demo.netlify.app/app/"


def is_products(response):
    return "/api/products" in response.url and response.ok


with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()

    with page.expect_response(is_products) as first:
        page.goto(URL)
    data = first.value.json()
    print(first.value.url)
    print("keys:", list(data), "| count:", data["count"], "| total:", data["total"])
    print("first item keys:", list(data["items"][0]))

    products = list(data["items"])
    pages = 1
    next_button = page.get_by_role("button", name="Next")
    while data["has_more"]:
        with page.expect_response(is_products) as later:
            next_button.click()
        data = later.value.json()
        products += data["items"]
        pages += 1
    print(pages, "pages,", len(products), "products,", len({item["sku"] for item in products}), "unique SKUs")
    print("status on the last page:", page.locator("#app-status").inner_text())
    browser.close()
