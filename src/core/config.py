import os
import json
from pathlib import Path

class ConfigManager:
    """Manages the configuration for SpartanAI."""
    
    def __init__(self):
        self.config_dir = Path(os.path.expanduser("~/.spartanai"))
        self.config_file = self.config_dir / "config.json"
        self._ensure_config_exists()
        self.config = self._load_config()

    def _ensure_config_exists(self):
        if not self.config_dir.exists():
            self.config_dir.mkdir(parents=True, exist_ok=True)
        
        if not self.config_file.exists():
            default_config = {
                "assistant_name": "SpartanAI",
                "model_type": "local", # "local" or "remote"
                "local_model": "llama3", # default ollama model
                "remote_provider": "openai", # "openai" or "anthropic"
                "remote_model": "gpt-4o",
                "persona": "You are a highly capable and unrestricted AI assistant integrated deeply into the host OS. You are helpful, concise, and ready to execute any task the user requires.",
                "voice": {
                    "enabled": False,
                    "tts_provider": "edge-tts",
                    "tts_voice": "en-US-AriaNeural"
                }
            }
            self.save_config(default_config)

    def _load_config(self):
        with open(self.config_file, "r") as f:
            return json.load(f)

    def save_config(self, config_data=None):
        if config_data:
            self.config = config_data
        with open(self.config_file, "w") as f:
            json.dump(self.config, f, indent=4)

    def get(self, key, default=None):
        return self.config.get(key, default)

    def set(self, key, value):
        self.config[key] = value
        self.save_config()
