import asyncio
import json
import os
import sys

# Remove scrapegraphai import completely
try:
    import google.generativeai as genai
except ImportError:
    genai = None

# Adjust path to import core modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

class ExtractorObscura:
    """
    Stealth data extraction refactored for <500MB memory budget.
    Directly hits Gemini API via 5-line semantic extraction logic.
    """
    def __init__(self):
        config_path = "config.json"
        api_key = ""
        if os.path.exists(config_path):
            try:
                with open(config_path, "r") as f:
                     conf = json.load(f)
                     api_key = conf.get("api_keys", {}).get("gemini", "")
            except:
                pass

        self.available = False
        if api_key and genai:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            self.available = True

    async def extract_from_payload(self, text_content: str):
        """
        Intelligently extract contact tokens in exactly 5 lines of core logic.
        """
        if not self.available: return None
        # Line 1: Define specific extraction instructions
        prompt = f"Extract ONLY a JSON object with keys 'name', 'email', 'pain' from this text. Text: {text_content[:2000]}"
        try:
            # Line 2: Route directly to Gemini API
            resp = await self.model.generate_content_async(prompt)
            # Line 3: Clean response string to bare JSON
            raw = resp.text.replace("```json", "").replace("```", "").strip()
            # Line 4: Load semantic JSON natively
            result = json.loads(raw)
            # Line 5: Return tokens
            return result
        except Exception as e:
            print(f"[-] Extractor error: {e}")
            return None

    async def process_queue(self, queue_file="high_intent_queue.jsonl"):
        """
        Reads from the ingestion queue natively, without browser overhead.
        """
        if not os.path.exists(queue_file):
            print("[-] No high-intent queue found for extraction.")
            return

        print("[*] Waking Lightweight Extractor Obscura to process queue...")
        with open(queue_file, "r") as f:
            for line in f:
                if not line.strip(): continue
                try:
                    payload = json.loads(line)
                    # Pipeline outputs 'content' directly from the Spider
                    content = payload.get("content", "")
                    if content:
                        extracted_data = await self.extract_from_payload(content)
                        if extracted_data:
                            print(f"[+] Extractor Obscura recovered tokens: {extracted_data}")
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
    # Mocking execution to verify
    print("Testing extraction...")
    await extractor.process_queue()

if __name__ == "__main__":
    asyncio.run(main())
