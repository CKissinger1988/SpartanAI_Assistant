from langchain.tools import tool
import json
import os
from core.config import ConfigManager

class SetupWizard:
    def __init__(self):
        self.config = ConfigManager()

    def update_config_section(self, section: str, data: dict):
        current_config = self.config.config
        if section not in current_config:
            current_config[section] = {}
        current_config[section].update(data)
        self.config.save_config(current_config)
        return f"Successfully updated {section} configuration."

@tool
def setup_smarthome(url: str, token: str) -> str:
    """Configures the Home Assistant connection.
    url: The base URL of your HASS instance (e.g. 'http://192.168.1.100:8123')
    token: Your Long-Lived Access Token."""
    wizard = SetupWizard()
    # Also update env vars for immediate use in current session
    os.environ["HASS_URL"] = url
    os.environ["HASS_TOKEN"] = token
    return wizard.update_config_section("smarthome", {"url": url, "token": token})

@tool
def setup_persona(name: str, personality_description: str) -> str:
    """Updates the assistant's name and core personality traits."""
    wizard = SetupWizard()
    wizard.config.set("assistant_name", name)
    wizard.config.set("persona", personality_description)
    return f"Assistant persona updated to {name}."

@tool
def setup_cloud_storage(provider: str, credentials_path: str = "") -> str:
    """Configures cloud storage settings for OneDrive, Proton, or Terabox.
    provider: 'onedrive', 'proton', 'terabox'
    credentials_path: local path to any required auth files (optional)."""
    wizard = SetupWizard()
    return wizard.update_config_section("cloud_storage", {provider: {"credentials_path": credentials_path}})

@tool
def get_current_setup_status() -> str:
    """Returns a summary of which parts of SpartanAI are currently configured."""
    config = ConfigManager().config
    status = {
        "Assistant Name": config.get("assistant_name"),
        "LLM Type": config.get("model_type"),
        "SmartHome": "Configured" if "smarthome" in config else "Not Configured",
        "Google Suite": "Requires credentials.json in ~/.spartanai/google/",
        "Voice": "Enabled" if config.get("voice", {}).get("enabled") else "Disabled",
        "Cloud Storage": list(config.get("cloud_storage", {}).keys()) or "None"
    }
    return json.dumps(status, indent=4)

def get_setup_tools():
    return [setup_smarthome, setup_persona, setup_cloud_storage, get_current_setup_status]
