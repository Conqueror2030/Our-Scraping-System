import os
import json
from typing import Dict, Any, Optional

try:
    import google.generativeai as genai
except ImportError:
    genai = None

class BrainRouter:
    """
    A multi-LLM brain interface designed for hyper-efficiency.
    Supports routing queries to various APIs based on configuration.
    """
    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path
        self.config = self._load_config()
        self._init_brains()

    def _load_config(self) -> Dict[str, Any]:
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r") as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading config: {e}")
                return {}
        return {}

    def reload_config(self):
        self.config = self._load_config()
        self._init_brains()

    def _init_brains(self):
        # Initialize Gemini if API key is present
        gemini_api_key = self.config.get("api_keys", {}).get("gemini")
        self.gemini_available = False
        if gemini_api_key and genai:
            try:
                genai.configure(api_key=gemini_api_key)
                # Ensure we have a placeholder model configured for 1.5 Flash
                self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                self.gemini_available = True
            except Exception as e:
                print(f"Failed to configure Gemini: {e}")

    async def generate_completion(self, prompt: str, brain_type: str = "gemini") -> Optional[str]:
        """
        Routes the prompt to the selected brain.
        """
        # If the user selects gemini, or defaults to it
        if brain_type == "gemini" or brain_type not in ["openai", "local"]:
            if self.gemini_available:
                try:
                    response = await self.gemini_model.generate_content_async(prompt)
                    return response.text
                except Exception as e:
                    print(f"Gemini API error: {e}")
                    return f"Error from Gemini: {e}"
            else:
                return "Gemini API key not configured or package missing."
        elif brain_type == "openai":
             return "OpenAI integration not yet configured (Placeholder)."
        elif brain_type == "local":
             return "Local model integration not yet configured (Placeholder)."

        return "Unknown brain type requested."

# Singleton instance for easy import across modules
brain_router = BrainRouter()
