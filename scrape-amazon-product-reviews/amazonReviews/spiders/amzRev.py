"""Collect the reviews that an Amazon product page shows, rendered by Splash.

The spider reads public product pages only. It never signs in.
"""
import scrapy
from scrapy_splash import SplashRequest

from ..items import AmazonreviewsItem

# The product used in the article. Add more product URLs to this list.
PRODUCT_URLS = [
    "https://www.amazon.com/ENHANCE-Headphone-Customizable-Lighting-Flexible/dp/B07DR59JLP/",
]

# Splash opens the page with Scrapy's headers, waits, then returns the HTML.
LUA_SCRIPT = """
function main(splash, args)
  assert(splash:go{args.url, headers=args.headers})
  assert(splash:wait(args.wait))
  splash:set_viewport_full()
  return {html = splash:html(), url = splash:url()}
end
"""


def text(node, xpath):
    """Join the text under an XPath match into one clean line."""
    return " ".join(" ".join(node.xpath(xpath).getall()).split())


class AmazonReviewsSpider(scrapy.Spider):
    name = "amazonReview"

    def start_requests(self):
        # scrapy-splash 0.11 needs start_requests(), not the newer async start().
        for url in PRODUCT_URLS:
            yield SplashRequest(
                url,
                callback=self.parse_product,
                endpoint="execute",
                args={"lua_source": LUA_SCRIPT, "wait": 5, "timeout": 90},
            )

    def parse_product(self, response):
        reviews = response.xpath('//*[@id="cm-cr-dp-review-list"]//*[@data-hook="review"]')
        if not reviews:
            self.logger.warning("No reviews shown on %s", response.url)
        for review in reviews:
            item = AmazonreviewsItem()
            item["reviewRating"] = text(review, './/i[contains(@data-hook, "review-star-rating")]//text()')
            item["commentTitle"] = text(review, './/*[@data-hook="review-title"]/span[last()]//text()')
            item["commentDate"] = text(review, './/*[@data-hook="review-date"]//text()')
            item["commentText"] = text(review, './/*[@data-hook="review-body"]//text()')
            yield item
