class SlowResponseMiddleware:
    """A downloader middleware: record the slowest response and count the slow ones."""

    def __init__(self, stats, limit):
        self.stats = stats
        self.limit = limit

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.stats, crawler.settings.getfloat("SLOW_RESPONSE_SECONDS", 0.5))

    def process_response(self, request, response):
        latency = request.meta.get("download_latency")
        if latency is not None:
            self.stats.max_value("download_latency_max", round(latency, 3))
            if latency > self.limit:
                self.stats.inc_value("slow_responses")
        return response
