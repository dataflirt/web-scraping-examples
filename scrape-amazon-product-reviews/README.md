# Scrape Amazon product reviews with Scrapy and Splash

Code for the DataFlirt article [How to Scrape Amazon Product Reviews using Scrapy Splash](https://dataflirt.com/blog/scrape-amazon-product-reviews/).

A Scrapy project that sends an Amazon product page through Splash, a headless browser running in Docker. It saves the reviews the page shows to `reviews.csv`. It reads public product pages only and never signs in. Reviewer names are not collected.

## What is here

```
scrape-amazon-product-reviews/
├── README.md
├── requirements.txt
├── scrapy.cfg
└── amazonReviews/
    ├── __init__.py
    ├── items.py          # the four review fields
    ├── middlewares.py    # created by scrapy startproject, not used
    ├── pipelines.py      # created by scrapy startproject, not used
    ├── settings.py       # Splash URL, middlewares, user agent, CSV feed
    └── spiders/
        ├── __init__.py
        └── amzRev.py     # the amazonReview spider
```

## Versions

`requirements.txt` pins Scrapy 2.13.4 and scrapy-splash 0.11.1, the newest pair that runs together.

- On Scrapy 2.14 and 2.15, the first request stops with `AttributeError: 'Downloader' object has no attribute '_get_slot_key'`.
- From Scrapy 2.16, `import scrapy_splash` fails with `ImportError: cannot import name 'canonicalize_url'`.

Keep the pin until scrapy-splash catches up. Scrapy prints a few deprecation warnings about `start_requests()` and the Splash middlewares. They do not stop the run. Tested with Python 3.13.

## Run it

Start Splash first. Docker must be running.

```bash
docker run -it -p 8050:8050 --rm scrapinghub/splash --max-timeout 3600
```

Then, in a second terminal, from this folder:

```bash
python3 -m venv amz
source amz/bin/activate          # Windows: amz\Scripts\activate
pip install -r requirements.txt
scrapy crawl amazonReview
```

The reviews land in `reviews.csv`, one row per review, with the columns `commentDate`, `commentText`, `commentTitle` and `reviewRating`. Each run replaces the file.

To read other products, add their URLs to `PRODUCT_URLS` in `amazonReviews/spiders/amzRev.py`.

## How it was checked

Every file compiles, and `scrapy list` finds the spider. It was run once against a local stand-in for Splash that returns a hand-written page with two reviews, and it wrote both rows to `reviews.csv`. The code has never been run against Amazon or any other live website.

## Limits

- Signed out, Amazon shows only the reviews on the product page, never the full review list. Some visits show none. The spider then logs `No reviews shown on <url>` and writes no rows.
- The selectors read Amazon's `data-hook` attributes: `review`, `review-star-rating`, `review-title`, `review-date` and `review-body`. Amazon changes its markup without notice. Check them in your browser's developer tools before a run.
- The Splash image is built for x86-64. On Apple silicon Macs, Docker runs it under emulation, which is slower.
- Splash's last release is 3.5, and it renders with its own WebKit engine. For pages that need a current Chromium, use a Playwright-based setup instead.

## Licence

MIT, copyright DataFlirt. See the repository's `LICENSE`.
