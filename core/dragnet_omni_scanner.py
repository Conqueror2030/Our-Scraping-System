import asyncio
import json
import os
import sys


# Adjust path to import pipeline modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

class DragnetOmniScanner:
    """
    Ingestion layer lightweight programmatic wrapper.
    Replaces heavy local memory loops with a Scrapy CrawlerProcess.
    """
    def __init__(self, config_path="config.json"):
        self.queue_file = "high_intent_queue.jsonl"

    async def run_scanner(self):
        """
        Triggers the YieldPainSpider programmatically via a fully isolated subprocess.
        This prevents ReactorNotRestartable errors from Twisted if the UI calls this multiple times.
        """
        print("[*] Booting Dragnet Omni Scanner Scrapy Pipeline...")
        try:
            # We run Scrapy in a completely isolated subprocess.
            # This guarantees the Twisted reactor is born and dies cleanly, keeping RAM usage low
            # and allowing infinite restarts from the UI loop.
            process = await asyncio.create_subprocess_exec(
                sys.executable, "-m", "scrapy", "runspider", "pipeline/pain_spider.py",
                "-s", f"FEEDS={{\"{self.queue_file}\": {{\"format\": \"jsonlines\", \"overwrite\": False}}}}",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await process.communicate()

            if process.returncode == 0:
                print("[+] Scrapy Pipeline completed. High intent queue populated.")
            else:
                print(f"[!] Scrapy Pipeline failed with code {process.returncode}.")
                print(f"Error details: {stderr.decode('utf-8')[:500]}")

        except Exception as e:
             print(f"[!] Subprocess execution error: {e}")

async def run_scanner():
    scanner = DragnetOmniScanner()
    await scanner.run_scanner()

if __name__ == "__main__":
    asyncio.run(run_scanner())
