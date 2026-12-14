"""Skip the HTML: read the store's JSON endpoint, page by cursor, into a DataFrame."""
import time

import httpx
import pandas as pd

from scraper.fetch import TIMEOUT, USER_AGENT

API = "https://scraping-demo.netlify.app/api/products"

started = time.perf_counter()
items, cursor = [], None
with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT) as client:
    while True:
        response = client.get(API, params={"cursor": cursor} if cursor else None)
        response.raise_for_status()
        data = response.json()
        items += data["items"]
        cursor = data["next_cursor"]
        if not data["has_more"]:
            break

df = pd.DataFrame(items)
print(f"{len(df)} products from {len(df) // 12} requests in {time.perf_counter() - started:.1f}s")
print(df[["sku", "name", "price", "rating", "in_stock"]].head(3).to_string(index=False))
