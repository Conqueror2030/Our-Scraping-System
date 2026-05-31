import asyncio
import json
import os
import sys

# Adjust path to import core modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from scrapegraphai.graphs import SmartScraperGraph

# Since ScrapeGraphAI requires an LLM to parse, we configure it.
# We will use Gemini if available.
def get_graph_config():
    config_path = "config.json"
    api_key = ""
    if os.path.exists(config_path):
        try:
            with open(config_path, "r") as f:
                 conf = json.load(f)
                 api_key = conf.get("api_keys", {}).get("gemini", "")
        except:
            pass

    return {
        "llm": {
            "api_key": api_key,
            "model": "gemini-1.5-flash",
        },
    }

class ExtractorObscura:
    """
    Stealth data extraction for the 1% high-intent gold posts.
    Mocks the Obscura rust headless browser and integrates ScrapeGraphAI
    for under 5 lines of logical execution extracting contact tokens.
    """
    def __init__(self):
        self.graph_config = get_graph_config()

    async def extract_from_payload(self, markdown_content: str):
        """
        Intelligently parse markdown and extract contact tokens in < 5 lines of logic.
        """
        # Line 1: Define extraction prompt
        prompt = "Extract user names, emails, and exact technical friction/pain points described in this text."

        # Line 2: Initialize SmartScraperGraph with content and config
        smart_scraper_graph = SmartScraperGraph(prompt=prompt, source=markdown_content, config=self.graph_config)

        # Line 3: Execute extraction asynchronously
        try:
            # Note: ScrapeGraphAI execute() is typically synchronous in early versions,
            # wrapping in to_thread prevents blocking the async loop.
            result = await asyncio.to_thread(smart_scraper_graph.run)

            # Line 4: Check result
            if result:
                 print(f"[+] Extractor Obscura recovered tokens: {result}")
                 return result
        except Exception as e:
            print(f"[-] Extractor error (API key may be missing): {e}")

        # Line 5: Fallback return
        return None

    async def process_queue(self, queue_file="high_intent_queue.jsonl"):
        """
        Reads from the ingestion queue, simulating the hydration of Obscura.
        """
        if not os.path.exists(queue_file):
            print("[-] No high-intent queue found for extraction.")
            return

        print("[*] Waking Extractor Obscura to process queue...")
        with open(queue_file, "r") as f:
            for line in f:
                if not line.strip(): continue
                try:
                    payload = json.loads(line)
                    # For demo purposes, we extract from the 'content' field
                    content = payload.get("content", "")
                    if content:
                        extracted_data = await self.extract_from_payload(content)
                        if extracted_data:
                            self._pass_to_closer(extracted_data)
                except Exception as e:
                    print(f"Queue processing error: {e}")

        # Empty the queue after processing to simulate dehydration
        open(queue_file, 'w').close()

    def _pass_to_closer(self, data):
        """
        Writes the extracted context to be picked up by the Ghost Closer.
        """
        closer_queue = "closer_queue.jsonl"
        with open(closer_queue, "a") as f:
            f.write(json.dumps(data) + "\n")
        print("[*] Sent targets to Ghost Closer queue.")

async def main():
    extractor = ExtractorObscura()
    # Simple test payload
    test_md = "# Help Wanted\nI am John Doe (john.doe@example.com) and I'm struggling with python async bottlenecks in my ScrapeGraph code."
    print("Testing extraction...")
    await extractor.extract_from_payload(test_md)

if __name__ == "__main__":
    asyncio.run(main())
