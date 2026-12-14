# How to scrape JavaScript websites

Code for the DataFlirt article [How to Scrape JavaScript Websites](https://dataflirt.com/blog/how-to-scrape-javascript-websites/).

The scripts scrape one page of [Brambleport](https://scraping-demo.netlify.app/), DataFlirt's fictional practice store. Its `/app/` section is drawn entirely by JavaScript: the HTML the server sends holds an empty container and no products.

## File tree

```
how-to-scrape-javascript-websites/
├── raw_html.py        step 1: what a plain HTTP request gets (0 products)
├── find_requests.py   step 2: list the data requests the page makes in the background
├── json_endpoint.py   route A: read the JSON endpoint directly, follow its cursor
├── render.py          route B: render the page in a headless browser, wait, read, click Next
├── stale_wait.py      the waiting mistake: a ready flag that is already set
├── requirements.txt   pinned dependencies
└── README.md
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
python raw_html.py
python find_requests.py
python json_endpoint.py
python render.py
python stale_wait.py
```

`raw_html.py` and `json_endpoint.py` need only `requests` and `beautifulsoup4`. The browser download is for `find_requests.py`, `render.py` and `stale_wait.py`.

## What each script prints

- `raw_html.py`: status 200, 4,150 bytes of HTML, `product cards: 0`, and the empty `<div id="app">`.
- `find_requests.py`: one line per background data request. On `/app/` there is one: `GET /api/products`, answering with JSON.
- `json_endpoint.py`: 10 requests of 12 products each, following `next_cursor` until `has_more` is false. Writes `products_json.csv` (120 rows).
- `render.py`: `cards right after goto: 0`, then 12 cards per rendered page for 10 pages. Writes `products_rendered.csv` (120 rows).

Both CSV files hold the same 120 products in the same order.

## The wait in `render.py`

After a click on "Next", the app sets `aria-busy="true"` on `#app` and shows 12 skeleton cards while it loads. Its `data-loaded="true"` attribute stays set from the first page. A wait on `#app[data-loaded="true"]` therefore returns at once and reads zero product cards. `stale_wait.py` shows it: `product cards: 0 | skeletons: 12`. The script waits for `#app:not([aria-busy]) #app-grid article.product-card` instead: the container is idle and real cards are inside it.

## Limits

- The scripts are written for this practice store. Another website needs its own selectors, its own ready signal and its own endpoint.
- One page at a time, one browser tab. No retries beyond the timeout.
- `json_endpoint.py` pauses 0.5 seconds between requests. Keep a pause when you point it at any other website.

Tested with Python 3.11, requests 2.34.2, beautifulsoup4 4.15.0 and Playwright 1.65.3.

## Use responsibly

The practice store is made to be scraped. On any other website, keep your request rate low and collect only pages the website lets automated clients fetch.
