from scrapy.exceptions import DropItem

REQUIRED = ("sku", "name", "price", "stock_qty")


class CleanProductPipeline:
    """Refuse incomplete items, then turn the text values into numbers."""

    def process_item(self, item):
        missing = [field for field in REQUIRED if not item.get(field)]
        if missing:
            raise DropItem(f"missing {missing} on {item.get('url')}")
        item["name"] = item["name"].strip()
        item["price"] = float(item["price"])
        item["rating"] = float(item["rating"])
        item["review_count"] = int(item["review_count"])
        item["stock_qty"] = int(item["stock_qty"])
        return item


class DuplicateSkuPipeline:
    """Drop a product the crawl has already seen."""

    def __init__(self):
        self.seen = set()

    def process_item(self, item):
        if item["sku"] in self.seen:
            raise DropItem(f"duplicate {item['sku']}")
        self.seen.add(item["sku"])
        return item
