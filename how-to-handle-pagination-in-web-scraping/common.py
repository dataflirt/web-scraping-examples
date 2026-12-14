"""Shared helpers for the five pagination examples."""
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://scraping-demo.netlify.app"
DELAY = 0.5        # seconds between requests
MAX_PAGES = 200    # safety cap: no loop here runs for ever

session = requests.Session()
session.headers["User-Agent"] = "pagination-examples/1.0 (+https://dataflirt.com/blog/how-to-handle-pagination-in-web-scraping/)"


def get(path_or_url):
    """Polite GET. Returns the response without raising, so callers can read 404."""
    time.sleep(DELAY)
    return session.get(urljoin(BASE, path_or_url), timeout=20)


def soup_of(response):
    return BeautifulSoup(response.text, "html.parser")


def card_row(card):
    """One product card -> one row."""
    return {
        "sku": card["data-sku"],
        "name": card.select_one(".product-card__title").get_text(strip=True),
        "price": float(card["data-price"]),
    }


def report(kind, pages, rows, key, expected):
    """Print the three numbers that prove a paginated scrape is complete."""
    unique = {row[key] for row in rows}
    status = "OK" if len(unique) == expected == len(rows) else "MISMATCH"
    print(f"{kind}: {pages} pages, {len(rows)} rows, {len(unique)} unique, "
          f"website says {expected} -> {status}")
    return status == "OK"
