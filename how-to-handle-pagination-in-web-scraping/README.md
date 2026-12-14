# How to handle pagination in web scraping

Code for the DataFlirt article [How to Handle Pagination in Web Scraping](https://dataflirt.com/blog/how-to-handle-pagination-in-web-scraping/).

Each script scrapes one kind of pagination on the practice store at https://scraping-demo.netlify.app/ (a fictional shop built for these examples). Each one ends by checking its row count against the total the store shows.

| Script | Kind of pagination | Page | How it knows it is done |
|---|---|---|---|
| `numbered.py` | Numbered pages, `?page=N` | `/catalog/` | The page count in the pagination bar; a 404 as backstop |
| `next_link.py` | A "Next" link only | `/reviews/` | The page has no `rel="next"` link |
| `cursor_api.py` | JSON with a cursor | `/api/products` | `has_more` is false |
| `load_more.py` | A "Load more" button | `/new-arrivals/` | `next` is null, or the button is gone |
| `infinite_scroll.py` | Infinite scroll | `/bestsellers/` | `next` is null, or the page marks the end |
| `split_by_category.py` | Splitting one listing into smaller ones | `/c/<category>/` | Each category's own page count |

`common.py` holds the shared parts: one HTTP session, a half-second delay between requests, a cap of 200 pages on every loop, and the final check.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python numbered.py
```

`load_more.py` and `infinite_scroll.py` follow the JSON the page calls, with no browser. Add `--browser` to click or scroll in a real browser instead:

```bash
playwright install chromium
python load_more.py --browser
python infinite_scroll.py --browser
```

To use a Chrome that is already installed, skip `playwright install` and set `PW_CHANNEL=chrome`.

## Expected output

```text
numbered: 10 pages, 120 rows, 120 unique, website says 120 -> OK
next link: 23 pages, 442 rows, 442 unique, website says 442 -> OK
cursor API: 10 pages, 120 rows, 120 unique, website says 120 -> OK
load more (JSON): 4 pages, 48 rows, 48 unique, website says 48 -> OK
infinite scroll (JSON): 5 pages, 60 rows, 60 unique, website says 60 -> OK
```

The reviews page shows no total, so `next_link.py` checks only that every review id is unique.

## Notes

- Tested with Python 3.13.
- The store's data never changes, so the numbers above stay the same.
- Keep the delay when you point this code at another website, and read that website's robots.txt first.
