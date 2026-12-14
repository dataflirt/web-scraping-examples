from scrapy.linkextractors import LinkExtractor
from scrapy.spiders import CrawlSpider, Rule

from brambleport.spiders.products import ProductsSpider


class CatalogCrawlSpider(CrawlSpider):
    """The same crawl written as rules: which links to follow, which to scrape."""

    name = "catalog_crawl"
    allowed_domains = ProductsSpider.allowed_domains
    start_urls = ProductsSpider.start_urls

    rules = (
        Rule(LinkExtractor(restrict_css="a.pagination__next")),
        Rule(LinkExtractor(restrict_css="#product-list"), callback="parse_product"),
    )

    parse_product = ProductsSpider.parse_product
