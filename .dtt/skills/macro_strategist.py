import sys
import os
import json
import asyncio
from datetime import datetime

# Adjust path to import core modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from core.brain_router import brain_router

class MacroStrategist:
    """
    Strategic Core: Runs macro analysis across tech nodes.
    Outputs a mutated, complex Google Dork queue into battle_plan.json.
    """
    def __init__(self):
        self.output_file = "battle_plan.json"

    async def run_analysis(self, custom_query: str = None):
        """
        Executes the analysis using the active Brain to generate targeted search vectors.
        """
        brain_router.reload_config()
        brain_type = brain_router.config.get("settings", {}).get("brain", "gemini")

        base_prompt = """
        You are a highly analytical technical strategist. Your goal is to identify software bottlenecks,
        active pain points, and friction in developer or business workflows.

        Generate a JSON array of complex search queries (Google Dorks) to find posts by individuals experiencing these pain points.
        The queries should target sites like LinkedIn, Twitter, GitHub issues, or StackOverflow.

        Example format required:
        [
            {"target": "linkedin", "dork": "site:linkedin.com/posts \\"short-form bottleneck\\" OR \\"repurpose workflow\\""},
            {"target": "github", "dork": "site:github.com/issues \\"memory leak in production\\" \\"help wanted\\""}
        ]

        ONLY output valid JSON.
        """

        if custom_query:
            base_prompt += f"\n\nFOCUS SPECIFICALLY ON THIS QUERY: {custom_query}"
        else:
            base_prompt += "\n\nFOCUS ON: trending venture matrices, high-value technical bottlenecks, and SaaS friction."

        print(f"[*] Macro Strategist requesting insights via {brain_type}...")

        raw_response = await brain_router.generate_completion(base_prompt, brain_type)

        if not raw_response or "Error" in raw_response:
            print(f"[!] Brain Error: {raw_response}")
            return self._fallback_plan()

        # Clean the response to ensure it's pure JSON
        cleaned_json = self._extract_json(raw_response)

        if cleaned_json:
            self._save_plan(cleaned_json)
            print(f"[+] Successfully generated dynamic battle plan with {len(cleaned_json)} vectors.")
            return cleaned_json
        else:
             print("[!] Failed to parse JSON from brain. Using fallback plan.")
             return self._fallback_plan()

    def _extract_json(self, text: str):
        try:
            # Handle markdown code blocks if the LLM adds them
            if text.startswith("```json"):
                text = text[7:]
            if text.endswith("```"):
                text = text[:-3]

            # Simple list parsing
            start_idx = text.find('[')
            end_idx = text.rfind(']') + 1
            if start_idx != -1 and end_idx != 0:
                json_str = text[start_idx:end_idx]
                return json.loads(json_str)
            return None
        except Exception as e:
            print(f"JSON Parse Error: {e}")
            return None

    def _fallback_plan(self):
        fallback = [
            {"target": "linkedin", "dork": 'site:linkedin.com/posts "workflow is broken" OR "too manual"'}
        ]
        self._save_plan(fallback)
        return fallback

    def _save_plan(self, plan_data):
        output_data = {
            "timestamp": datetime.now().isoformat(),
            "vectors": plan_data
        }
        with open(self.output_file, "w") as f:
            json.dump(output_data, f, indent=4)


async def main():
    strategist = MacroStrategist()
    await strategist.run_analysis()

if __name__ == "__main__":
    asyncio.run(main())
