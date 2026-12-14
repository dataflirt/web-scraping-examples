"""Three parsing habits for marketplace product pages, shown on a practice store.

Runs against Brambleport (https://scraping-demo.netlify.app/), a fictional store
built for DataFlirt's examples. It never requests any other website.

1. Read label and value pairs by their label text, never by position.
2. Join a price that is split across tags, and keep the crossed-out price apart.
3. Store a rank with the list it belongs to and the time it was read.
"""
import json
import re
import sys
import time
from datetime import datetime, timezone
from decimal import Decimal
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://scraping-demo.netlify.app"
USER_AGENT = "dataflirt-examples/1.0 (+you@example.com)"
DELAY = 1.0

session = requests.Session()
session.headers["User-Agent"] = USER_AGENT
calls = 0


def get(path):
    """One polite GET. Waits after every request and backs off on 429 and 503."""
    global calls
    for wait in (0, 5, 20):
        time.sleep(wait)
        resp = session.get(urljoin(BASE, path), timeout=30)
        calls += 1
        time.sleep(DELAY)
        if resp.status_code not in (429, 503):
            resp.raise_for_status()
            return resp
    sys.exit(f"gave up on {path}: HTTP {resp.status_code}")


def soup_of(path):
    return BeautifulSoup(get(path).text, "html.parser")


def money(text):
    """'$2,368.00' -> Decimal('2368.00'). Stops on anything that is not one price."""
    found = re.findall(r"\d[\d,]*\.\d{2}", text)
    if len(found) != 1:
        sys.exit(f"expected one price, got {found} in {text!r}")
    return Decimal(found[0].replace(",", ""))


def pairs(soup):
    """Every label and value on a product page, keyed by the label's text."""
    out = {}
    for dt in soup.select("dl.product__meta dt"):
        out[dt.get_text(strip=True)] = dt.find_next_sibling("dd").get_text(strip=True)
    for row in soup.select("table#specs tr"):
        label, value = (td.get_text(strip=True) for td in row.find_all("td"))
        out[label] = value
    return out


def deal_cards(soup):
    """The 26 cards on /deals/. No class name on that page means anything."""
    for link in soup.select('a[href^="/product/"]'):
        card = link.parent
        price_box = link.find_next_sibling("div")
        now, was = price_box.find_all("div", recursive=False)
        sku = card.find("b", string="SKU").find_next_sibling("i").get_text(strip=True)
        yield {"sku": sku, "url": link["href"],
               "price": money(now.get_text()),       # '$' + '2,368' + '.' + '00'
               "list_price": money(was.get_text())}


def bestseller_ranks():
    """SKU -> rank for the 60 products on /bestsellers/ (12 in the HTML, 48 in JSON)."""
    soup = soup_of("/bestsellers/")
    ranks = {}
    for card in soup.select("article.product-card"):
        text = card.select_one(".product-card__rank").get_text(strip=True)
        ranks[card["data-sku"]] = int(re.fullmatch(r"#(\d+)", text).group(1))
    nxt = soup.select_one("#scroll-sentinel").get("data-next")
    while nxt:
        batch = get(nxt).json()
        for item in batch["items"]:
            ranks[item["sku"]] = item["rank"]
        nxt = batch.get("next")
    return ranks


def main():
    read_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    cards = list(deal_cards(soup_of("/deals/")))
    ranks = bestseller_ranks()
    if sorted(ranks.values()) != list(range(1, len(ranks) + 1)):
        sys.exit("ranks are not a clean 1..N run")

    records = []
    for card in cards:
        page = soup_of(card["url"])
        shown = money(page.select_one(".product__price .price:not(.price--was)").get_text())
        if shown != card["price"]:
            sys.exit(f"{card['sku']}: listing says {card['price']}, product page says {shown}")
        if card["list_price"] <= card["price"]:
            sys.exit(f"{card['sku']}: crossed-out price is not above the price")
        fields = pairs(page)
        if fields.get("SKU") != card["sku"]:
            sys.exit(f"{card['url']}: SKU label missing or different")
        rank = ranks.get(card["sku"])
        records.append({
            "sku": card["sku"],
            "title": page.select_one("h1.product__title").get_text(strip=True),
            "price": str(card["price"]),
            "list_price": str(card["list_price"]),
            "rank": {"list": "bestsellers", "position": rank, "read_at": read_at} if rank else None,
            "fields": fields,
            "read_at": read_at,
        })

    with open("records.jsonl", "w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    ranked = sum(1 for r in records if r["rank"])
    labels = sorted({k for r in records for k in r["fields"]})
    print(f"{len(cards)} deal cards, {len(ranks)} bestseller ranks, {calls} requests")
    print(f"wrote {len(records)} records to records.jsonl")
    print(f"listing price matched the product page on {len(records)} of {len(cards)}")
    print(f"{ranked} of them hold a bestseller rank, {len(records) - ranked} hold none")
    print(f"{len(labels)} different labels read by name")


if __name__ == "__main__":
    main()
