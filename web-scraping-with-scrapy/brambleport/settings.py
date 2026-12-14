BOT_NAME = "brambleport"
SPIDER_MODULES = ["brambleport.spiders"]
NEWSPIDER_MODULE = "brambleport.spiders"

# Say who you are. Put your own contact here.
USER_AGENT = "brambleport-example/1.0 (contact: you@example.com)"

# `scrapy startproject` in Scrapy 2.20 writes these two lines as
#     CONCURRENT_REQUESTS_PER_DOMAIN = 1
#     DOWNLOAD_DELAY = 1
# which is one request a second. The values below let AutoThrottle set the pace instead.
ROBOTSTXT_OBEY = True
CONCURRENT_REQUESTS_PER_DOMAIN = 4
DOWNLOAD_DELAY = 0.25
DOWNLOADER_MIDDLEWARE_RESPONSE_EXCEPTIONS = True
FEED_EXPORT_ENCODING = "utf-8"

# AutoThrottle: adjust the delay to how fast the website answers.
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
AUTOTHROTTLE_MAX_DELAY = 30
AUTOTHROTTLE_TARGET_CONCURRENCY = 4

# While you write selectors, keep every page on disk and re-run without the network:
#     scrapy crawl products -s HTTPCACHE_ENABLED=True
# The pages are stored under .scrapy/httpcache/.

# A response slower than this many seconds is counted in the stats (see middlewares.py).
SLOW_RESPONSE_SECONDS = 0.5

# Retries: on by default; listed here so the numbers are in view.
RETRY_TIMES = 2
RETRY_HTTP_CODES = [429, 500, 502, 503, 504, 522, 524, 408]

LOG_LEVEL = "INFO"

ITEM_PIPELINES = {
    "brambleport.pipelines.CleanProductPipeline": 100,
    "brambleport.pipelines.DuplicateSkuPipeline": 200,
}

DOWNLOADER_MIDDLEWARES = {
    "brambleport.middlewares.SlowResponseMiddleware": 543,
}

# One file per run, columns in a fixed order.
FEEDS = {
    "output/products.csv": {
        "format": "csv",
        "mode": "overwrite",
        "fields": ["sku", "name", "brand", "category", "price", "rating",
                   "review_count", "stock_qty", "colour", "listed_on", "url"],
    },
    "output/products.jsonl": {"format": "jsonlines", "mode": "overwrite"},
}
