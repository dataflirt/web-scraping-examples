"""Route A. Skip the page. Read the JSON endpoint the page itself calls, and follow its cursor."""
import csv
import time

import requests

BASE = "https://scraping-demo.netlify.app"
USER_AGENT = "js-scraping-example/1.0 (you@example.com)"  # put your own contact address here
DELAY = 0.5   # seconds between requests
FIELDS = ["sku", "name", "brand", "category", "price", "rating", "review_count", "stock_text", "url"]

session = requests.Session()
session.headers["User-Agent"] = USER_AGENT

started = time.perf_counter()
products, cursor, requests_made = [], None, 0
while True:
    params = {"cursor": cursor} if cursor else {}
    response = session.get(f"{BASE}/api/products", params=params, timeout=30)
    response.raise_for_status()
    data = response.json()
    requests_made += 1
    products.extend(data["items"])
    print(f"request {requests_made}: {data['count']} items, next_cursor={data['next_cursor']}")
    if not data["has_more"]:
        break
    cursor = data["next_cursor"]
    time.sleep(DELAY)

with open("products_json.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(products)

print(f"{len(products)} of {data['total']} products in {requests_made} requests, "
      f"{time.perf_counter() - started:.1f} s -> products_json.csv")
print("first:", {k: products[0][k] for k in ("sku", "name", "price", "stock_text")})
