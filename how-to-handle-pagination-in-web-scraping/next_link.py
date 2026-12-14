"""Next link only: /reviews/ has no page numbers and no total.

Stop condition: the page has no a[rel="next"].
Guard: never fetch a URL twice, so a link loop cannot trap the scraper.
"""
from common import MAX_PAGES, get, report, soup_of


def review_row(review):
    return {
        "id": review["data-review-id"],
        "sku": review["data-sku"],
        "rating": int(review["data-rating"]),
    }


def scrape():
    url, visited, rows = "/reviews/", set(), []
    while url and url not in visited and len(visited) < MAX_PAGES:
        visited.add(url)
        soup = soup_of(get(url))
        rows += [review_row(review) for review in soup.select("article.review")]
        next_link = soup.select_one('a.next-link[rel="next"]')
        url = next_link["href"] if next_link else None
    return len(visited), rows


if __name__ == "__main__":
    pages, rows = scrape()
    # The page shows no total, so the check is: every review id is unique.
    report("next link", pages, rows, "id", expected=len(rows))
    print("newest:", rows[0]["id"], "| oldest:", rows[-1]["id"])
