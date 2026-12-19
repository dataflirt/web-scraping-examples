# One row per review. Reviewer names are left out on purpose.
import scrapy


class AmazonreviewsItem(scrapy.Item):
    reviewRating = scrapy.Field()
    commentTitle = scrapy.Field()
    commentDate = scrapy.Field()
    commentText = scrapy.Field()
