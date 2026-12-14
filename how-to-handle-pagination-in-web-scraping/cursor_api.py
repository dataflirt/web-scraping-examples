"""Cursor pagination: /api/products returns JSON with next_cursor.

Stop condition: has_more is false (next_cursor is null).
A cursor is opaque: pass it back unchanged, never build one yourself.
"""
from common import MAX_PAGES, get, report


def scrape():
    rows, pages, cursor, expected = [], 0, None, None
    while pages < MAX_PAGES:
        path = "/api/products" + (f"?cursor={cursor}" if cursor else "")
        data = get(path).json()
        rows += [{"sku": item["sku"], "name": item["name"], "price": item["price"]}
                 for item in data["items"]]
        pages += 1
        expected = data["total"]
        cursor = data["next_cursor"]
        if not data["has_more"] or not cursor:
            break
    return pages, rows, expected


if __name__ == "__main__":
    pages, rows, expected = scrape()
    report("cursor API", pages, rows, "sku", expected)
