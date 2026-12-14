"""Numbered pages: /catalog/?page=N.

Stop condition: the page count the website prints in its pagination bar.
Backstop: a page past the end answers 404.
"""
from common import MAX_PAGES, card_row, get, report, soup_of


def scrape():
    first = soup_of(get("/catalog/?page=1"))
    total_pages = int(first.select_one("nav.pagination")["data-total-pages"])
    expected = int(first.select_one(".results-count__total").get_text())

    rows, pages = [], 0
    for page in range(1, min(total_pages, MAX_PAGES) + 1):
        response = get(f"/catalog/?page={page}")
        if response.status_code == 404:      # walked past the last page
            break
        cards = soup_of(response).select("#product-list article.product-card")
        if not cards:                        # an empty page also means the end
            break
        rows += [card_row(card) for card in cards]
        pages += 1
    return pages, rows, expected


if __name__ == "__main__":
    pages, rows, expected = scrape()
    report("numbered", pages, rows, "sku", expected)
    print("first:", rows[0]["sku"], "| last:", rows[-1]["sku"])
