import scrapy

from brambleport.items import ProductItem


class ProductsSpider(scrapy.Spider):
    """Walk the catalog page by page and scrape every product page."""

    name = "products"
    allowed_domains = ["scraping-demo.netlify.app"]
    start_urls = ["https://scraping-demo.netlify.app/catalog/"]

    def parse(self, response):
        # Every product on this catalog page goes to parse_product.
        yield from response.follow_all(css="#product-list a.product-card__link", callback=self.parse_product)
        # The last page has no "Next" link, so the crawl ends on its own.
        yield from response.follow_all(css='a.pagination__next[rel="next"]', callback=self.parse)

    def parse_product(self, response):
        product = response.css("article.product")
        meta = product.css("dl.product__meta")
        yield ProductItem(
            sku=product.attrib["data-sku"],
            name=product.css("h1.product__title::text").get(),
            brand=product.attrib["data-brand"],
            category=product.attrib["data-category"],
            price=product.css(".product__price .price::attr(data-price)").get(),
            rating=product.css(".product__rating::attr(data-rating)").get(),
            review_count=product.css(".rating__count::text").re_first(r"\d+"),
            stock_qty=product.css(".product__stock::attr(data-stock-qty)").get(),
            colour=meta.xpath('.//dt[text()="Colour"]/following-sibling::dd[1]/text()').get(),
            listed_on=meta.css("time::attr(datetime)").get(),
            url=response.url,
        )
