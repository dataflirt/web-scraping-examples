"""When a listing caps its results, split it into smaller listings and add them up.

The practice store has no cap, so this only shows the method:
scrape each category on its own, then check the union against the full catalog.
"""
from common import MAX_PAGES, card_row, get, soup_of

CATEGORIES = ["laptops", "monitors", "keyboards", "mice", "bags", "chargers-docks"]


def scrape_listing(path):
    first = soup_of(get(path))
    total_pages = int(first.select_one("nav.pagination")["data-total-pages"])
    rows = [card_row(c) for c in first.select("#product-list article.product-card")]
    for page in range(2, min(total_pages, MAX_PAGES) + 1):
        soup = soup_of(get(f"{path}?page={page}"))
        rows += [card_row(c) for c in soup.select("#product-list article.product-card")]
    return rows


if __name__ == "__main__":
    seen = {}
    for category in CATEGORIES:
        rows = scrape_listing(f"/c/{category}/")
        print(f"{category}: {len(rows)} rows")
        seen.update({row["sku"]: row for row in rows})
    catalog_total = int(soup_of(get("/catalog/")).select_one(".results-count__total").get_text())
    status = "OK" if len(seen) == catalog_total else "MISMATCH"
    print(f"all categories: {len(seen)} unique, catalog says {catalog_total} -> {status}")
