"""Scrape the Brambleport practice store and time the fetch stage.

    python run.py --mode session     one request at a time, one reused connection
    python run.py --mode plain       one request at a time, a new connection each
    python run.py --mode async       five requests in flight at once
"""
import argparse
import csv
import sys
import time
from dataclasses import asdict, fields

from scraper import fetch, parse
from scraper.models import Product

START_URL = "https://scraping-demo.netlify.app/catalog/"
EXPECTED = 120
OUTPUT = "products.csv"


def product_urls(session):
    """Walk the catalog pages and collect every product URL."""
    urls, page = [], START_URL
    while page:
        response = session.get(page, timeout=fetch.TIMEOUT)
        response.raise_for_status()
        links, page = parse.catalog_links(response.text, response.url)
        urls += links
    return urls


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--mode", choices=["plain", "session", "async"], default="session")
    args.add_argument("--limit", type=int, default=5, help="async only: requests in flight")
    options = args.parse_args()

    session = fetch.make_session()
    urls = product_urls(session)
    print(f"catalog: {len(urls)} product URLs")

    started = time.perf_counter()
    if options.mode == "plain":
        pages = fetch.fetch_plain(urls)
    elif options.mode == "session":
        pages = fetch.fetch_session(urls, session)
    else:
        pages = fetch.fetch_async(urls, options.limit)
    print(f"fetch ({options.mode}): {len(pages)} pages in {time.perf_counter() - started:.1f}s")

    products = [parse.parse_product(pages[url], url) for url in urls]
    skus = {product.sku for product in products}
    if len(products) != EXPECTED or len(skus) != EXPECTED:
        sys.exit(f"count check failed: {len(products)} rows, {len(skus)} unique SKUs")

    with open(OUTPUT, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=[field.name for field in fields(Product)])
        writer.writeheader()
        writer.writerows(asdict(product) for product in products)
    print(f"wrote {OUTPUT}: {len(products)} rows")


if __name__ == "__main__":
    main()
