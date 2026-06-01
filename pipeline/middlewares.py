from scrapy.http import HtmlResponse
import asyncio

try:
    from scrapling.fetchers import StealthySession
    scrapling_available = True
except ImportError:
    scrapling_available = False

class ScraplingStealthMiddleware:
    """
    Custom Downloader Middleware that uses Scrapling to stealthily fetch URLs
    while maintaining a minimal RAM profile via a shared session.
    """
    def __init__(self):
        self.session = None
        if scrapling_available:
            # Initialize a single session to reuse across requests, protecting i5 CPU cycles.
            # Intentionally omitting solve_cloudflare=True per safety guidelines.
            self.session = StealthySession(headless=True)

    def process_request(self, request, spider):
        if not scrapling_available or not self.session:
            spider.logger.warning("Scrapling not available, falling back to default Scrapy fetcher.")
            return None # Proceed to other middlewares/default Scrapy fetcher

        spider.logger.debug(f"Fetching {request.url} using ScraplingStealthMiddleware")

        # Hydrate the session with custom cookies if present
        cookies = request.meta.get('cookies')
        if cookies and isinstance(cookies, dict):
             spider.logger.debug("Injecting cookies into Scrapling session.")
             # Scrapling uses httpx/requests-like cookie syntax on the session
             self.session.cookies.update(cookies)

        try:
             # Run the fetch synchronously blocking the twisted thread pool,
             # which is fine since we constrained concurrent requests heavily.
             page = self.session.get(request.url)

             # page.content is bytes in underlying standard clients, page.text is str.
             # We pass the raw bytes directly to Scrapy's HtmlResponse `body`.
             body = page.content if hasattr(page, 'content') else b''

             # Return an HtmlResponse to short-circuit the Scrapy downloader
             return HtmlResponse(
                 url=request.url,
                 status=page.status_code,
                 body=body,
                 encoding='utf-8',
                 request=request
             )
        except Exception as e:
             spider.logger.error(f"Scrapling fetch failed for {request.url}: {e}")
             # Return None to let Scrapy try its default downloader if scrapling fails entirely
             return None
