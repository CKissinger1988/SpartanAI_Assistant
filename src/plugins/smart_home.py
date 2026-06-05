import os
import json
import requests
from langchain.tools import tool

class HomeAssistantManager:
    def __init__(self):
        self.base_url = os.environ.get("HASS_URL")
        self.token = os.environ.get("HASS_TOKEN")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    def is_configured(self):
        return bool(self.base_url and self.token)

    def call_api(self, endpoint, method="GET", data=None):
        if not self.is_configured():
            return "Error: Home Assistant HASS_URL or HASS_TOKEN not set in environment."
        
        url = f"{self.base_url.rstrip('/')}/api/{endpoint.lstrip('/')}"
        try:
            if method == "GET":
                response = requests.get(url, headers=self.headers, timeout=10)
            else:
                response = requests.post(url, headers=self.headers, json=data, timeout=10)
            
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return f"HASS API Error: {str(e)}"

@tool
def control_smart_home(device_id: str, action: str, parameters: str = "") -> str:
    """Control Smart Home and IoT devices via Home Assistant.
    Actions: 'turn_on', 'turn_off', 'toggle', 'status', 'list_devices'.
    device_id: Home Assistant entity_id (e.g., 'light.living_room').
    parameters: JSON string for extra data (e.g., '{"brightness": 255}')."""
    
    hass = HomeAssistantManager()
    
    if action == "list_devices":
        result = hass.call_api("states")
        if isinstance(result, list):
            entities = [f"{e['entity_id']} ({e.get('attributes', {}).get('friendly_name', 'N/A')})" for e in result]
            return "Available Devices:\n" + "\n".join(entities)
        return str(result)

    if action == "status":
        result = hass.call_api(f"states/{device_id}")
        return json.dumps(result, indent=2)

    # For turn_on/off/toggle, we map to services
    domain = device_id.split('.')[0] if '.' in device_id else "homeassistant"
    service = action
    
    data = {"entity_id": device_id}
    if parameters:
        try:
            data.update(json.loads(parameters))
        except:
            return "Error: Invalid JSON parameters."

    result = hass.call_api(f"services/{domain}/{service}", method="POST", data=data)
    return f"Service {domain}.{service} called for {device_id}. Response: {json.dumps(result)}"

def get_smart_home_tools():
    return [control_smart_home]
