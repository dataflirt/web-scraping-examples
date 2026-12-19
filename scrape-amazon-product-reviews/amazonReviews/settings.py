# Settings for the amazonReviews project.
# Scrapy 2.13 with scrapy-splash 0.11, the newest pair that runs together.

BOT_NAME = "amazonReviews"
SPIDER_MODULES = ["amazonReviews.spiders"]
NEWSPIDER_MODULE = "amazonReviews.spiders"
ADDONS = {}

# Defaults written by `scrapy startproject`: one request at a time, one second apart.
ROBOTSTXT_OBEY = True
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 1
FEED_EXPORT_ENCODING = "utf-8"

# Ask for the desktop page that the selectors were written against.
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36"
)

# Splash runs in Docker on this machine (see README.md).
SPLASH_URL = "http://localhost:8050"

DOWNLOADER_MIDDLEWARES = {
    "scrapy_splash.SplashCookiesMiddleware": 723,
    "scrapy_splash.SplashMiddleware": 725,
    "scrapy.downloadermiddlewares.httpcompression.HttpCompressionMiddleware": 810,
}
SPIDER_MIDDLEWARES = {
    "scrapy_splash.SplashDeduplicateArgsMiddleware": 100,
}
REQUEST_FINGERPRINTER_CLASS = "scrapy_splash.SplashRequestFingerprinter"

# Every run replaces reviews.csv in the folder you run from.
FEEDS = {
    "reviews.csv": {"format": "csv", "overwrite": True},
}
