import os
import subprocess
import requests
import json
from stem.control import Controller
from stem.process import launch_tor_with_config
from langchain.tools import tool

class TorManager:
    def __init__(self):
        self.tor_process = None
        self.proxy_port = 9050
        self.control_port = 9051

    def start_tor(self):
        """Starts a local Tor process if not already running."""
        try:
            # Check if Tor is already running on proxy port
            s = requests.get(f"http://127.0.0.1:{self.proxy_port}", timeout=1)
            return "Tor is already running."
        except:
            try:
                self.tor_process = launch_tor_with_config(
                    config={
                        'SocksPort': str(self.proxy_port),
                        'ControlPort': str(self.control_port),
                    },
                    take_ownership=True
                )
                return "Tor started successfully."
            except Exception as e:
                return f"Failed to start Tor: {str(e)}"

    def get_proxies(self):
        return {
            'http': f'socks5h://127.0.0.1:{self.proxy_port}',
            'https': f'socks5h://127.0.0.1:{self.proxy_port}'
        }

@tool
def manage_tor(action: str) -> str:
    """Manage the local Tor daemon.
    Actions: 'start', 'status', 'new_identity'."""
    mgr = TorManager()
    if action == "start":
        return mgr.start_tor()
    elif action == "status":
        try:
            requests.get("http://127.0.0.1:9050", timeout=1)
            return "Tor is ACTIVE on port 9050."
        except:
            return "Tor is INACTIVE."
    elif action == "new_identity":
        try:
            with Controller.from_port(port=9051) as controller:
                controller.authenticate()
                controller.signal("NEWNYM")
            return "Successfully requested new Tor identity."
        except Exception as e:
            return f"Error requesting new identity: {str(e)}"
    return "Invalid action."

@tool
def fetch_url_secure(url: str, use_tor: bool = False) -> str:
    """Fetches a URL securely. Can optionally route through Tor for anonymity."""
    mgr = TorManager()
    proxies = mgr.get_proxies() if use_tor else None
    
    try:
        response = requests.get(url, proxies=proxies, timeout=30, verify=True)
        response.raise_for_status()
        
        if 'application/json' in response.headers.get('Content-Type', ''):
            return json.dumps(response.json(), indent=2)[:4000]
            
        return response.text[:4000] + "\n...[truncated]"
    except Exception as e:
        return f"Secure fetch failed for {url}: {str(e)}"

def get_network_tools():
    return [fetch_url_secure, manage_tor]
