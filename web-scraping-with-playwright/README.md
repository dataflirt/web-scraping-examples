# Web scraping with Playwright

Code for the DataFlirt article [Web Scraping with Playwright: Wait Less & Read the JSON](https://dataflirt.com/blog/web-scraping-with-playwright/).

Seven short Python scripts, one per feature. Each runs on [Brambleport](https://scraping-demo.netlify.app/), a fictional store that DataFlirt hosts for scraping practice. Its `/app/` pages are drawn by JavaScript.

## What each script shows

| Script | Feature | Practice page |
|---|---|---|
| `first_scrape.py` | Launch, open a page, read product cards with a locator | `/app/` |
| `locators.py` | Auto-waiting, strict mode, narrowing a locator, `evaluate_all` | `/app/` |
| `read_json.py` | `expect_response`: read the JSON the page fetches and page through it | `/app/` |
| `block_requests.py` | Routes: count requests by type, abort images, fonts and media | `/bestsellers/` |
| `many_pages.py` | Async API, a semaphore, and two isolated browser contexts | `/app/product/?sku=...` |
| `context_cost.py` | Time a browser launch against a new context | none |
| `trace_run.py` | Record `trace.zip` for the trace viewer | `/app/` |

## Run them

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
python first_scrape.py
```

To use a Chrome that is already installed, skip `playwright install` and change `launch()` to `launch(channel="chrome")`.

After `python trace_run.py`, open the recording with `playwright show-trace trace.zip`.

## Output

From runs on 14 December 2026 (Python 3.13, playwright 1.65.3). Timings change from run to run.

```text
$ python first_scrape.py
12 products
{'sku': 'BP-LAP-001', 'name': 'Orvane Go 14', 'price': 628.0}

$ python locators.py
status after 1.32 s: Showing 1 to 12 of 120 products
Locator.inner_text: Error: strict mode violation: locator(".product-card__title") resolved to 12 elements:
count: 12 | first: Orvane Go 14 | last: Kestrow Slate 14
cards with 'Studio': 2
cards low on stock: 2
next button enabled: True
loop: 12 rows in 36 ms | evaluate_all: 12 rows in 12 ms | same data: True
Locator.inner_text: Timeout 2000ms exceeded.

$ python read_json.py
https://scraping-demo.netlify.app/api/products
keys: ['items', 'count', 'total', 'next_cursor', 'has_more'] | count: 12 | total: 120
first item keys: ['sku', 'name', 'brand', 'category', 'price', 'list_price', 'currency', 'rating', 'review_count', 'in_stock', 'stock_text', 'url', 'image', 'added', 'app_url']
10 pages, 120 products, 120 unique SKUs
status on the last page: Showing 109 to 120 of 120 products

$ python block_requests.py
no route | loaded: {'document': 1, 'script': 5, 'image': 24, 'stylesheet': 1, 'fetch': 1} | aborted: {} | cards: 24 | 1.69 s
blocking | loaded: {'document': 1, 'stylesheet': 1, 'script': 5, 'fetch': 1} | aborted: {'image': 24} | cards: 24 | 1.53 s

$ python many_pages.py
1 at a time: 12 pages in 13.7 s
4 at a time: 12 pages in 5.4 s | same rows: True
{'sku': 'BP-LAP-001', 'name': 'Orvane Go 14', 'price': '628.00', 'specs': 14}
context A: yes | context B: None

$ python context_cost.py
launch 351 ms, second launch 114 ms, contexts [10, 2, 2, 2, 2] ms

$ python trace_run.py
Showing 13 to 24 of 120 products
trace.zip: 1610 KB
```

## Notes

- `many_pages.py` opens at most four pages at a time. Keep limits modest on any website you do not run.
- After adding a route, compare the row count with and without it. A blocked script can leave a page half drawn.
- The sync API does not run inside a running `asyncio` loop, for example in a Jupyter notebook. Use the async API there.
