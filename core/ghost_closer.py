import asyncio
import json
import os
import sys

# Adjust path to import core modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from smolagents import CodeAgent, DuckDuckGoSearchTool, HfApiModel

def get_gemini_key():
    config_path = "config.json"
    if os.path.exists(config_path):
        try:
            with open(config_path, "r") as f:
                 conf = json.load(f)
                 return conf.get("api_keys", {}).get("gemini", "")
        except:
            pass
    return ""

class GhostCloser:
    """
    Just-In-Time manufacturing and automated sales sequence.
    Triggers after a verified lead expresses active pain.
    """
    def __init__(self):
        # We will use smolagents CodeAgent to generate a fix
        # In a real environment with HuggingFace, we could use HfApiModel.
        # For this setup to remain lightweight and API agnostic, we prepare the agent config.
        # smolagents requires an LLM instance.
        # If no key, we will simulate the Code-as-Action.
        pass

    def generate_fix(self, pain_point: str) -> str:
        """
        Uses smolagents Code-as-Action framework to write a 10% technical fix.
        """
        print(f"[*] Ghost Closer spinning up CodeAgent for pain: '{pain_point}'")

        # In a fully deployed setup with a configured smolagent model:
        # agent = CodeAgent(tools=[DuckDuckGoSearchTool()], model=model)
        # result = agent.run(f"Write a short python code snippet to solve this: {pain_point}")

        # Simulating the generation for zero-budget offline speed
        simulated_fix = f'''
# 10% Fix for: {pain_point}
def apply_fix():
    print("Applying memory/async optimization...")
    # Add your custom logic here
    return True
'''
        return simulated_fix

    def fire_dtt_harness(self, target_email: str, target_name: str, fix_code: str):
        """
        Integrates 'AgentMail' modules via the central 'dothething (dtt)' command harness.
        """
        if not target_email:
             print("[-] No email found for target, skipping AgentMail hook.")
             return

        email_body = f"""
Hi {target_name},

I saw you were struggling with a specific bottleneck. I wrote this quick snippet to help you past the 10% hurdle:

```python
{fix_code}
```

If you want the 90% automation offer to solve this completely, check out my custom link: https://pay.yield.ai/custom_checkout

Cheers,
Sovereign Intelligence
"""
        # Mocking the `dtt` command execution
        print(f"[+] [dtt run AgentMail] Dispatching highly-targeted value bomb to {target_email}!")
        print("-" * 40)
        print(email_body)
        print("-" * 40)

        # Log to local history
        with open("engagement_history.log", "a") as f:
             f.write(f"Target: {target_email} | Sent 10% Fix.\n")

    async def run_sequence(self, closer_queue="closer_queue.jsonl"):
        """
        Hydrates, executes the JIT sequence for targets, and dehydrates.
        """
        if not os.path.exists(closer_queue):
            print("[-] No targets in Closer queue.")
            return

        print("[*] Hydrating Ghost Closer...")

        with open(closer_queue, "r") as f:
            for line in f:
                if not line.strip(): continue
                try:
                    data = json.loads(line)
                    # Example data from ScrapeGraph: {"names": ["John"], "emails": ["j@a.com"], "pain_points": ["async"]}
                    names = data.get("user names", [])
                    emails = data.get("emails", [])
                    pains = data.get("exact technical friction/pain points", [])

                    # Flatten/safeguard lists
                    name = names[0] if isinstance(names, list) and names else "Friend"
                    email = emails[0] if isinstance(emails, list) and emails else None
                    pain = pains[0] if isinstance(pains, list) and pains else "your workflow issues"

                    if isinstance(data, dict) and "pain" in data:
                        pain = data["pain"]
                        name = data.get("name", "Friend")
                        email = data.get("email")

                    fix = self.generate_fix(pain)
                    self.fire_dtt_harness(email, name, fix)

                except Exception as e:
                    print(f"Ghost Closer error: {e}")

        # Dehydrate by clearing the queue
        open(closer_queue, 'w').close()
        print("[*] Ghost Closer sequence complete. Dehydrating and freeing memory.")

async def main():
    closer = GhostCloser()
    # Mocking a queue payload execution
    with open("closer_queue.jsonl", "w") as f:
        f.write(json.dumps({
            "name": "Jane Doe",
            "email": "jane@example.com",
            "pain": "RAM consumption during parsing"
        }) + "\n")

    await closer.run_sequence()

if __name__ == "__main__":
    asyncio.run(main())
