from textual.app import App, ComposeResult
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Header, Footer, Input, Label, Button, Select, Log
from textual.binding import Binding
import json
import os
import asyncio

CONFIG_FILE = "config.json"

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        except:
            pass
    return {"api_keys": {}, "social_tokens": {}, "settings": {"brain": "gemini"}}

def save_config(config_data):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config_data, f, indent=4)

class SettingsScreen(Container):
    def compose(self) -> ComposeResult:
        config = load_config()

        with Vertical(id="settings-container"):
            yield Label("Configuration & Secrets", id="settings-header")

            yield Label("Gemini API Key:")
            yield Input(placeholder="AIzaSy...", id="gemini-key", value=config.get("api_keys", {}).get("gemini", ""), password=True)

            yield Label("SearxNG URL (optional):")
            yield Input(placeholder="http://localhost:8080", id="searxng-url", value=config.get("settings", {}).get("searxng_url", ""))

            yield Label("Discord/Telegram Token:")
            yield Input(placeholder="Token...", id="social-token", value=config.get("social_tokens", {}).get("default", ""), password=True)

            yield Label("Select Brain Engine:")
            yield Select(
                [("Gemini 1.5 Flash", "gemini"), ("OpenAI (Placeholder)", "openai"), ("Local Model", "local")],
                id="brain-select",
                value=config.get("settings", {}).get("brain", "gemini")
            )

            yield Button("Save Configuration", id="save-btn", variant="success")

class RunScreen(Container):
    def compose(self) -> ComposeResult:
        with Vertical(id="run-container"):
            yield Label("Sovereign Intelligence Operations", id="run-header")
            yield Label("Custom Search/Pain Query (Leave blank for autonomous strategy):")
            yield Input(placeholder="e.g. Find developers struggling with python async", id="custom-query")

            with Horizontal():
                yield Button("Start Macro Strategist", id="start-macro", variant="primary")
                yield Button("Start Omni Scanner", id="start-scanner", variant="warning")

            yield Log(id="activity-log", highlight=True)

class YieldAI(App):
    """Yield.ai Sovereign Intelligence Terminal UI."""

    CSS = """
    #settings-container, #run-container {
        padding: 1 2;
        width: 100%;
        height: 100%;
    }

    #settings-header, #run-header {
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
        background: $accent;
        color: $text;
        width: 100%;
        padding: 1;
    }

    Input {
        margin-bottom: 1;
    }

    Button {
        margin-right: 1;
        margin-top: 1;
        margin-bottom: 1;
    }

    Log {
        height: 1fr;
        border: solid $accent;
        background: $surface;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit", show=True),
        Binding("t", "toggle_view", "Toggle Settings/Run", show=True)
    ]

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        self.settings_screen = SettingsScreen(id="settings-view")
        self.run_screen = RunScreen(id="run-view")
        self.run_screen.display = False # Hide initially

        yield self.settings_screen
        yield self.run_screen
        yield Footer()

    def action_toggle_view(self) -> None:
        if self.settings_screen.display:
            self.settings_screen.display = False
            self.run_screen.display = True
        else:
            self.settings_screen.display = True
            self.run_screen.display = False

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id
        if button_id == "save-btn":
            self.save_configuration()
            self.notify("Configuration Saved successfully!")
        elif button_id == "start-macro":
            await self.start_macro_strategist()
        elif button_id == "start-scanner":
            await self.start_omni_scanner()

    def save_configuration(self):
        config = load_config()
        config["api_keys"]["gemini"] = self.query_one("#gemini-key", Input).value
        config["settings"]["searxng_url"] = self.query_one("#searxng-url", Input).value
        config["settings"]["brain"] = self.query_one("#brain-select", Select).value
        config["social_tokens"]["default"] = self.query_one("#social-token", Input).value
        save_config(config)

    async def start_macro_strategist(self):
        log = self.query_one(Log)
        query = self.query_one("#custom-query", Input).value
        log.write_line(f"[*] Starting Macro Strategist...")
        if query:
            log.write_line(f"[*] Using custom query: {query}")
        else:
            log.write_line(f"[*] Running autonomous deep research across tech nodes...")

        # Asynchronously call the script as a subprocess
        process = await asyncio.create_subprocess_exec(
            "python", ".dtt/skills/macro_strategist.py",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        # We don't await completion to avoid blocking the UI,
        # but we let the user know it's running.
        log.write_line("[*] Dispatched to async subprocess executor. Check battle_plan.json soon.")

    async def start_omni_scanner(self):
        log = self.query_one(Log)
        log.write_line(f"[*] Booting Dragnet Omni Scanner...")
        log.write_line(f"[*] Initializing pysimdjson ultra-fast filter...")
        log.write_line(f"[*] Warning: Starting websocket listeners...")

        # Asynchronously call the script as a subprocess
        process = await asyncio.create_subprocess_exec(
            "python", "core/dragnet_omni_scanner.py",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        log.write_line("[*] Dispatched Omni Scanner. Monitoring logs in background.")

if __name__ == "__main__":
    app = YieldAI()
    app.run()
