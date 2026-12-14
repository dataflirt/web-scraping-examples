"""Parse the same 120 product pages three ways and time each.

1. Beautiful Soup on Python's built-in html.parser
2. Beautiful Soup on the lxml parser
3. lxml on its own, with XPath
"""
import time

import lxml.html

from run import product_urls
from scraper import fetch, parse


def parse_with_lxml(html, url):
    """The same five core fields, read with lxml and XPath only."""
    root = lxml.html.fromstring(html).xpath('//article[@class="product"]')[0]
    return {
        "sku": root.get("data-sku"),
        "name": root.xpath('.//h1[@class="product__title"]/text()')[0].strip(),
        "price": float(root.xpath('.//p[@class="product__price"]/span/@data-price')[0]),
        "rating": float(root.xpath('.//p[contains(@class, "product__rating")]/@data-rating')[0]),
        "stock_qty": int(root.xpath('.//p[contains(@class, "product__stock")]/@data-stock-qty')[0]),
    }


def best_of(runs, work):
    best = float("inf")
    for _ in range(runs):
        started = time.perf_counter()
        result = work()
        best = min(best, time.perf_counter() - started)
    return best * 1000, result


urls = product_urls(fetch.make_session())
pages = fetch.fetch_async(urls)
size = sum(len(html) for html in pages.values()) / len(pages) / 1024
print(f"{len(pages)} pages, {size:.1f} KB each on average")

for parser in ("html.parser", "lxml"):
    ms, products = best_of(5, lambda: [parse.parse_product(pages[u], u, parser) for u in urls])
    print(f"Beautiful Soup + {parser:11} {ms:5.0f} ms")

ms, rows = best_of(5, lambda: [parse_with_lxml(pages[u], u) for u in urls])
print(f"lxml + XPath                {ms:5.0f} ms")
assert [row["sku"] for row in rows] == [product.sku for product in products]
