"""Build a product feed from the Brambleport practice store.

One JSON Lines record per product. Each record reads the page's JSON-LD first,
then the HTML for the fields the JSON-LD does not carry. The run stops when the
record count differs from the count the store prints.
"""
import json
import re
import sys
import time
from datetime import datetime, timezone

import requests
from bs4 import BeautifulSoup

BASE = "https://scraping-demo.netlify.app"
USER_AGENT = "product-feed-example/1.0 (you@example.com)"
DELAY = 1.0

session = requests.Session()
session.headers["User-Agent"] = USER_AGENT


def get(path):
    """Fetch one page, politely. Wait and retry on HTTP 429 and 503."""
    for attempt in range(4):
        response = session.get(BASE + path, timeout=30)
        if response.status_code in (429, 503):
            time.sleep(int(response.headers.get("Retry-After", 10 * (attempt + 1))))
            continue
        response.raise_for_status()
        time.sleep(DELAY)
        return response.text
    sys.exit(f"gave up on {path}")


def product_urls():
    """Every product URL from the sitemap, in order, without repeats."""
    locs = re.findall(r"<loc>([^<]+)</loc>", get("/sitemap.xml"))
    paths = [loc.replace(BASE, "") for loc in locs if "/product/" in loc]
    return list(dict.fromkeys(paths))


def store_total():
    """The product count the store prints on its catalog page."""
    soup = BeautifulSoup(get("/catalog/"), "html.parser")
    return int(soup.select_one(".results-count")["data-total"])


def json_ld_product(soup):
    """The schema.org Product block of a page, or None."""
    for tag in soup.find_all("script", type="application/ld+json"):
        data = json.loads(tag.string)
        if data.get("@type") == "Product":
            return data
    return None


def must(soup, selector):
    """A selector that matches nothing stops the run."""
    node = soup.select_one(selector)
    if node is None:
        sys.exit(f"selector matched nothing: {selector}")
    return node


def read_product(path):
    soup = BeautifulSoup(get(path), "html.parser")
    ld = json_ld_product(soup)
    if ld is None:
        sys.exit(f"no JSON-LD Product on {path}")
    offer = ld["offers"]

    # Fields only the HTML carries on this store.
    shown = must(soup, ".product__price .price:not(.price--was)")
    was = soup.select_one(".product__price .price--was")
    stock = must(soup, ".product__stock")
    specs = {row.find_all("td")[0].get_text(strip=True): row.find_all("td")[1].get_text(strip=True)
             for row in soup.select("#specs tr")}

    # The two price sources must agree before the record is kept.
    if float(offer["price"]) != float(shown["data-price"]):
        sys.exit(f"price mismatch on {path}: JSON-LD {offer['price']}, page {shown['data-price']}")

    return {
        "sku": ld["sku"],
        "name": ld["name"],
        "brand": ld["brand"]["name"],
        "category": ld["category"],
        "price": float(offer["price"]),
        "currency": offer["priceCurrency"],
        "list_price": float(was["data-price"]) if was else float(offer["price"]),
        "availability": offer["availability"].rsplit("/", 1)[-1],
        "stock_qty": int(stock["data-stock-qty"]),
        "rating": ld.get("aggregateRating", {}).get("ratingValue"),
        "review_count": ld.get("aggregateRating", {}).get("reviewCount", 0),
        "images": ld["image"],
        "specs": specs,
        "url": BASE + path,
        "scraped_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def main():
    expected = store_total()
    paths = product_urls()
    records = [read_product(path) for path in paths]
    skus = {record["sku"] for record in records}

    print(f"store prints {expected} products, sitemap lists {len(paths)}, unique SKUs {len(skus)}")
    if not (expected == len(paths) == len(skus)):
        sys.exit("counts differ: feed not written")

    with open("products.jsonl", "w", encoding="utf-8") as out:
        for record in records:
            out.write(json.dumps(record, ensure_ascii=False) + "\n")

    on_offer = sum(r["list_price"] > r["price"] for r in records)
    out_of_stock = sum(r["availability"] == "OutOfStock" for r in records)
    print(f"wrote {len(records)} records to products.jsonl")
    print(f"{on_offer} carry a list price above the selling price (HTML only)")
    print(f"{out_of_stock} are out of stock")


if __name__ == "__main__":
    main()
