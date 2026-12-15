# Scraping architecture patterns: a shared browser pool

Code for the DataFlirt article [Scalable Scraping Architecture Patterns & When to Use Each](https://dataflirt.com/blog/scraping-architecture-patterns/).

The scripts render 16 product pages of [Brambleport](https://scraping-demo.netlify.app/), DataFlirt's fictional practice store. Its `/app/product/` pages are drawn entirely by JavaScript, so each one needs a browser.

## File tree

```
scraping-architecture-patterns/
├── browser_pool.py      one browser launched once, 4 workers pull jobs from a queue, a fresh context per job
├── browser_per_job.py   baseline: the same 16 pages, a new browser launched and closed for every job
├── requirements.txt     pinned dependencies
└── README.md
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
python browser_pool.py
python browser_per_job.py
```

## What each script prints

- `browser_pool.py`: one line per product (`sku`, `title`, `price`), sorted by SKU, then `shared browser, 4 contexts: 16/16 pages in N s`. A failed page is printed with its error name, and the other workers keep going.
- `browser_per_job.py`: `browser per job, 4 at a time: 16/16 pages in N s`.

Both scripts render four pages at a time. The only difference is where the browser starts. Three runs on a laptop took 8.7, 9.3 and 12.9 seconds with the shared browser, and 11.0, 13.5 and 16.5 seconds with a browser per job. Your times depend on your machine and network.

## Why a context per job

A browser context has its own cookies and storage, and it opens without a new browser process. Closing it after each job frees that job's memory and leaves nothing behind for the next one.

## Limits

- Written for this practice store. Another website needs its own selectors and its own ready signal.
- One machine, one browser, a fixed pool of four. No retries beyond the default timeout.
- The queue lives in memory. A crash loses the jobs still waiting in it.

Tested with Python 3.11 and Playwright 1.61.0.

## Use responsibly

The practice store is made to be scraped. On any other website, keep your request rate low and collect only pages the website lets automated clients fetch.
