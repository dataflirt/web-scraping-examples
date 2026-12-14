"""Scrape every product of the Brambleport practice store into one CSV file.

The run has three steps: walk the catalog pages, open each product page,
then check the result against the total the store itself prints.
"""
import csv
import sys
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

START_URL = "https://scraping-demo.netlify.app/catalog/"
USER_AGENT = "first-scraper/1.0 (contact: you@example.com)"  # put your own contact here
DELAY = 1.0          # seconds between requests
MAX_RETRIES = 3
OUTPUT = "products.csv"
FIELDS = ["sku", "name", "brand", "category", "price", "currency", "rating",
          "review_count", "in_stock", "stock_qty", "colour", "listed_on", "url"]

session = requests.Session()
session.headers["User-Agent"] = USER_AGENT


def fetch(url):
    """Get one page. Wait and retry when the server says it is busy."""
    for attempt in range(1, MAX_RETRIES + 1):
        response = session.get(url, timeout=20)
        if response.status_code in (429, 503):
            wait = int(response.headers.get("Retry-After", 5 * attempt))
            print(f"  {response.status_code} on {url}, waiting {wait}s")
            time.sleep(wait)
            continue
        response.raise_for_status()
        time.sleep(DELAY)
        return BeautifulSoup(response.text, "html.parser")
    raise RuntimeError(f"gave up on {url} after {MAX_RETRIES} tries")


def need(node, what, url):
    """Stop the run when a selector that must match finds nothing."""
    if node is None:
        raise ValueError(f"missing {what} on {url}")
    return node


def parse_card(card, page_url):
    """Read one product card on a catalog page."""
    link = need(card.select_one("a.product-card__link"), "product link", page_url)
    rating = need(card.select_one(".product-card__rating"), "rating", page_url)
    count = need(card.select_one(".rating__count"), "review count", page_url)
    return {
        "sku": card["data-sku"],
        "name": need(card.select_one(".product-card__title"), "title", page_url).get_text(strip=True),
        "brand": need(card.select_one(".product-card__brand"), "brand", page_url).get_text(strip=True),
        "category": card["data-category"],
        "price": float(card["data-price"]),
        "currency": need(card.select_one(".price"), "price", page_url)["data-currency"],
        "rating": float(rating["data-rating"]),
        "review_count": int(count.get_text().strip("()").split()[0]),
        "in_stock": card["data-in-stock"] == "true",
        "url": urljoin(page_url, link["href"]),
    }


def parse_product(soup, url):
    """Read the fields that only the product page shows."""
    stock = need(soup.select_one(".product__stock"), "stock", url)
    meta = {dt.get_text(strip=True): dt.find_next_sibling("dd")
            for dt in soup.select("dl.product__meta dt")}
    return {
        "stock_qty": int(stock["data-stock-qty"]),
        "colour": need(meta.get("Colour"), "colour", url).get_text(strip=True),
        "listed_on": need(meta.get("Listed on"), "listed date", url).find("time")["datetime"],
    }


def scrape_catalog():
    """Follow the Next link from page to page. Return the products and the store's own total."""
    products, url, expected = [], START_URL, None
    while url:
        soup = fetch(url)
        cards = soup.select("#product-list article.product-card")
        if not cards:
            raise ValueError(f"no product cards on {url}")
        if expected is None:
            expected = int(need(soup.select_one(".results-count__total"), "total", url).get_text())
        products += [parse_card(card, url) for card in cards]
        print(f"{url}  {len(cards)} products")
        next_link = soup.select_one('a.pagination__next[rel="next"]')
        url = urljoin(url, next_link["href"]) if next_link else None
    return products, expected


def main():
    products, expected = scrape_catalog()
    for number, product in enumerate(products, start=1):
        product.update(parse_product(fetch(product["url"]), product["url"]))
        if number % 20 == 0:
            print(f"product pages: {number}/{len(products)}")

    skus = {product["sku"] for product in products}
    print(f"rows: {len(products)}  unique SKUs: {len(skus)}  store says: {expected}")
    if len(products) != expected or len(skus) != expected:
        sys.exit("count check failed: nothing written")

    with open(OUTPUT, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(products)
    print(f"wrote {OUTPUT}")


if __name__ == "__main__":
    main()
