# Web scraping with Python

Code for the DataFlirt article [Web Scraping with Python](https://dataflirt.com/blog/web-scraping-with-python/).

Everything runs against [Brambleport](https://scraping-demo.netlify.app/), a fictional practice store built for these examples. Its 120 products never change, so the data you get matches the article. Timings depend on your connection.

## Layout

```
web-scraping-with-python/
├── scraper/
│   ├── models.py        the Product record (a dataclass)
│   ├── fetch.py         three ways to fetch: plain calls, one session, async with a cap
│   └── parse.py         HTML in, Product out; no network code
├── run.py               scrape the store, time the fetch stage, write products.csv
├── compare_parsers.py   time three ways to parse the same 120 pages
├── from_api.py          read the store's JSON endpoint into a DataFrame
├── analyze.py           load products.csv with pandas, fix types, summarise
└── requirements.txt     pinned versions
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py --mode session
python run.py --mode async
python compare_parsers.py
python from_api.py
python analyze.py
```

`run.py` takes `--mode plain`, `--mode session` or `--mode async`. With `async`, `--limit` sets how many requests are in flight at once (default 5).

Tested on Python 3.13. pandas 3 needs Python 3.11 or later.

## What each script shows

- **`run.py`**: the same 120 product pages fetched three ways. A session reuses one connection. Async sends several requests at once, capped by a semaphore.
- **`compare_parsers.py`**: Beautiful Soup on `html.parser`, Beautiful Soup on `lxml`, and lxml alone with XPath. The lxml-only version reads five fields.
- **`from_api.py`**: the store's listing data in 10 JSON requests, with a cursor.
- **`analyze.py`**: types, a duplicate check, a per-category summary and a clean CSV.

## Limits

- The async cap of 5 suits this practice store. Use a lower cap and a pause on a website you do not own.
- Retries cover HTTP 429 and 5xx responses only.
- The selectors belong to Brambleport. Another website needs its own.

Before you point this at another website, put your own contact address in `USER_AGENT` in `scraper/fetch.py`.
