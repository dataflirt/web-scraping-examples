# Web scraping with Scrapy

Code for the DataFlirt article [Web Scraping with Scrapy](https://dataflirt.com/blog/web-scraping-with-scrapy/).

A complete Scrapy project that scrapes [Brambleport](https://scraping-demo.netlify.app/), a fictional practice store built for these examples. Its 120 products never change, so your item count matches the article. Timings depend on your connection.

## Layout

```
web-scraping-with-scrapy/
├── scrapy.cfg                  tells the scrapy command where the settings are
├── requirements.txt            pinned version
└── brambleport/
    ├── items.py                the ProductItem fields
    ├── pipelines.py            clean each item, drop incomplete ones and duplicates
    ├── middlewares.py          a small downloader middleware that records slow responses
    ├── settings.py             pace, retries, pipelines, feeds
    └── spiders/
        ├── products.py         the spider: catalog pages, then product pages
        └── catalog_crawl.py    the same crawl as a CrawlSpider with rules
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
scrapy crawl products
```

The run writes `output/products.csv` and `output/products.jsonl` and ends with Scrapy's stats.

More commands used in the article:

```bash
# Try selectors on one page before writing a spider
scrapy shell https://scraping-demo.netlify.app/catalog/

# The pace `scrapy startproject` sets by default: one request a second
scrapy crawl products -s CONCURRENT_REQUESTS_PER_DOMAIN=1 -s DOWNLOAD_DELAY=1 -s AUTOTHROTTLE_ENABLED=False

# Keep pages on disk, then re-run without the network
scrapy crawl products -s HTTPCACHE_ENABLED=True

# Stop early and write one extra file
scrapy crawl products -s CLOSESPIDER_ITEMCOUNT=5 -O output/sample.json

# The CrawlSpider version
scrapy crawl catalog_crawl
```

Tested on Python 3.13 with Scrapy 2.20.0, which needs Python 3.11 or later.

## Limits

- The pace in `settings.py` suits this practice store. Lower `CONCURRENT_REQUESTS_PER_DOMAIN` and `AUTOTHROTTLE_TARGET_CONCURRENCY` on a website you do not own.
- The store's pages are plain HTML. A page that draws its data with JavaScript needs a different approach.
- The selectors belong to Brambleport. Another website needs its own.

Before you point this at another website, put your own contact address in `USER_AGENT` in `brambleport/settings.py`.
