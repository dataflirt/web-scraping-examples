import scrapy


class ProductItem(scrapy.Item):
    sku = scrapy.Field()
    name = scrapy.Field()
    brand = scrapy.Field()
    category = scrapy.Field()
    price = scrapy.Field()
    rating = scrapy.Field()
    review_count = scrapy.Field()
    stock_qty = scrapy.Field()
    colour = scrapy.Field()
    listed_on = scrapy.Field()
    url = scrapy.Field()
