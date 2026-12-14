"""Measure what AI extraction would cost on a real page, and check its output.

Runs against Brambleport (https://scraping-demo.netlify.app/), a fictional
store that DataFlirt hosts for scraping practice. For each product page it:

1. extracts ten fields with CSS selectors and times the parse
2. reads the same fields from the page's JSON-LD block, as a cross-check
3. measures the text a language model would receive (raw HTML, the <main>
   element, and the visible text of <main>) and estimates its tokens
4. prices one extraction per page for any model prices you pass in

It also contains check_record(), which tests any extracted record against
the page it came from. Use it on model output before you store it.

    python measure_extraction.py --pages 12 --price small=0.10,0.50 --price large=2,10
    python measure_extraction.py --demo-check
"""

import argparse
import json
import re
import statistics
import time

import requests
from bs4 import BeautifulSoup

BASE = "https://scraping-demo.netlify.app"
# Put your own project name and contact page here.
HEADERS = {"User-Agent": "ai-extraction-tutorial/1.0 (+https://dataflirt.com/blog/web-scraping-with-ai/)"}
DELAY = 1.0            # seconds between requests
CHARS_PER_TOKEN = 4    # rough rule; count real tokens with your provider's token counter

_last = 0.0


def fetch(path):
    global _last
    wait = DELAY - (time.monotonic() - _last)
    if wait > 0:
        time.sleep(wait)
    response = requests.get(BASE + path, headers=HEADERS, timeout=30)
    _last = time.monotonic()
    response.raise_for_status()
    return response.text


def label_value(soup, label):
    """The <dd> or spec cell next to a label, or None."""
    for dt in soup.select("dl.product__meta dt"):
        if dt.get_text(strip=True) == label:
            return dt.find_next_sibling("dd").get_text(strip=True)
    for tr in soup.select("table#specs tr"):
        cells = tr.find_all("td")
        if len(cells) == 2 and cells[0].get_text(strip=True) == label:
            return cells[1].get_text(strip=True)
    return None


def by_selectors(html):
    soup = BeautifulSoup(html, "lxml")
    product = soup.select_one("article.product")
    price = soup.select_one(".product__price .price")
    return {
        "sku": product["data-sku"],
        "name": soup.select_one("h1.product__title").get_text(strip=True),
        "brand": product["data-brand"],
        "price": float(price["data-price"]),
        "currency": price["data-currency"],
        "in_stock": "stock--out" not in soup.select_one(".product__stock")["class"],
        "rating": float(soup.select_one(".product__rating")["data-rating"]),
        "review_count": int(re.search(r"\d+", soup.select_one(".product__rating .rating__count").get_text()).group()),
        "colour": label_value(soup, "Colour"),
        "warranty": label_value(soup, "Warranty"),
    }


def by_json_ld(html):
    soup = BeautifulSoup(html, "lxml")
    for script in soup.select('script[type="application/ld+json"]'):
        data = json.loads(script.string)
        if data.get("@type") == "Product":
            offer, rating = data["offers"], data["aggregateRating"]
            return {
                "sku": data["sku"],
                "name": data["name"],
                "brand": data["brand"]["name"],
                "price": float(offer["price"]),
                "currency": offer["priceCurrency"],
                "in_stock": offer["availability"].endswith("/InStock"),
                "rating": float(rating["ratingValue"]),
                "review_count": int(rating["reviewCount"]),
                "colour": data.get("color"),
            }
    return None


def model_inputs(html):
    """The three inputs you could send to a model, in characters."""
    soup = BeautifulSoup(html, "lxml")
    main = soup.select_one("main")
    text = re.sub(r"\s+", " ", main.get_text(" ", strip=True))
    return {"raw HTML": len(html), "<main> HTML": len(str(main)), "<main> text": len(text)}, text


def page_text(html):
    """Visible text plus every attribute value: some fields (a currency code,
    a stock flag) live only in attributes."""
    soup = BeautifulSoup(html, "lxml")
    attrs = " ".join(str(v) for tag in soup.find_all(True) for v in tag.attrs.values())
    return re.sub(r"\s+", " ", soup.get_text(" ", strip=True) + " " + attrs)


def check_record(record, html, required=("sku", "name", "price")):
    """Return a list of problems. An empty list means every value was found
    on the page. Catches missing fields and values the page never shows.
    It cannot catch a real value put in the wrong field."""
    text = page_text(html)  # visible text plus attribute values
    problems = [f"{f}: missing" for f in required if record.get(f) in (None, "")]
    for field, value in record.items():
        if value is None or isinstance(value, bool):
            continue
        if isinstance(value, (int, float)):
            found = any(form in text for form in {f"{value:,.2f}", f"{value:g}", str(value)})
        else:
            found = str(value) in text
        if not found:
            problems.append(f"{field}: {value!r} is not on the page")
    return problems


def parse_prices(items):
    prices = {}
    for item in items or []:
        name, pair = item.split("=")
        prices[name] = tuple(float(x) for x in pair.split(","))
    return prices


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pages", type=int, default=12, help="product pages to measure (12 per catalog page)")
    parser.add_argument("--price", action="append", help="NAME=INPUT,OUTPUT in dollars per million tokens")
    parser.add_argument("--demo-check", action="store_true", help="run check_record on a hand-edited record")
    args = parser.parse_args()

    catalog = BeautifulSoup(fetch("/catalog/"), "lxml")
    paths = [a["href"] for a in catalog.select("a.product-card__link")][: args.pages]

    if args.demo_check:
        html = fetch(paths[0])
        record = by_selectors(html)
        edited = dict(record, price=599.0, colour="Space Grey", warranty="5-year")
        print("Selector record:   ", check_record(record, html) or "no problems")
        print("Hand-edited record:", check_record(edited, html))
        return

    parse_ms, sizes, agree, records = [], [], 0, []
    for path in paths:
        html = fetch(path)
        start = time.perf_counter()
        record = by_selectors(html)
        parse_ms.append((time.perf_counter() - start) * 1000)
        records.append(record)
        ld = by_json_ld(html)
        if ld and all(record[k] == v for k, v in ld.items()):
            agree += 1
        sizes.append(model_inputs(html)[0])

    print(f"Pages measured: {len(paths)}")
    print(f"Selector parse time per page: median {statistics.median(parse_ms):.1f} ms, max {max(parse_ms):.1f} ms")
    print(f"Selector record matches JSON-LD on {agree} of {len(paths)} pages")
    print("Example record:", json.dumps(records[0]))

    out_chars = statistics.median(len(json.dumps(r)) for r in records)
    print(f"\nModel input per page (median characters, estimated tokens at {CHARS_PER_TOKEN} characters each):")
    medians = {}
    for key in sizes[0]:
        chars = statistics.median(s[key] for s in sizes)
        medians[key] = chars / CHARS_PER_TOKEN
        print(f"  {key:12} {chars:>8,.0f} characters  ~{medians[key]:>6,.0f} tokens")
    out_tokens = out_chars / CHARS_PER_TOKEN
    print(f"  output JSON  {out_chars:>8,.0f} characters  ~{out_tokens:>6,.0f} tokens")

    for name, (price_in, price_out) in parse_prices(args.price).items():
        print(f"\nEstimated cost, model '{name}' (${price_in}/M input, ${price_out}/M output):")
        for key, tokens in medians.items():
            per_page = (tokens * price_in + out_tokens * price_out) / 1_000_000
            print(f"  {key:12} ${per_page:.5f} per page   ${per_page * 100_000:,.0f} per 100,000 pages")


if __name__ == "__main__":
    main()
