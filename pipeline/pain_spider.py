import scrapy
import json
import os

class YieldPainSpider(scrapy.Spider):
    name = "yield_pain_spider"

    custom_settings = {
        'CONCURRENT_REQUESTS': 4,
        'DOWNLOAD_DELAY': 1,
        'LOG_LEVEL': 'INFO',
        'DOWNLOADER_MIDDLEWARES': {
            'pipeline.middlewares.ScraplingStealthMiddleware': 543,
        }
    }

    def start_requests(self):
        """
        Reads target search URLs or vectors from our localized battle_plan.json.
        """
        plan_file = "battle_plan.json"
        if not os.path.exists(plan_file):
            self.logger.warning("No battle_plan.json found. Skipping scrape.")
            return

        try:
            with open(plan_file, "r") as f:
                plan = json.load(f)
                vectors = plan.get("vectors", [])
        except Exception as e:
            self.logger.error(f"Failed to read battle_plan.json: {e}")
            return

        # Fallback dummy targets for testing if the plan was abstract search queries rather than concrete URLs
        urls = []
        for vec in vectors:
            target = vec.get("target")
            # If dorks were provided, in a real scenario we'd query SearxNG,
            # for this pipeline we'll simulate hitting a forum URL directly.
            if target == "linkedin":
                urls.append("https://news.ycombinator.com/item?id=39000000") # Dummy URL 1
            elif target == "github":
                urls.append("https://github.com/issues") # Dummy URL 2

        # If no explicit URLs, fallback to some general developer hubs
        if not urls:
             urls = ["https://news.ycombinator.com/ask"]

        for url in urls:
            yield scrapy.Request(url=url, callback=self.parse)

    def parse(self, response):
        """
        Extracts active technical pain elements using fast CSS selectors.
        """
        # We target multiple potential CSS elements across standard platforms
        texts = response.css('.feed-shared-update-v2__description ::text, div.fb-group-post-text ::text, div.comment span.commtext ::text, p ::text').getall()

        # Clean and join the text
        clean_text = " ".join([t.strip() for t in texts if t.strip()])

        if clean_text:
            yield {
                "source_url": response.url,
                "content": clean_text
            }
