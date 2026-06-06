import os
import subprocess
import requests
import json
from stellar_sdk import Server, Keypair, TransactionBuilder, Network, Asset
from langchain.tools import tool

class PiNetworkManager:
    def __init__(self):
        self.api_url = "https://api.minepi.com/v2"
        self.api_key = os.environ.get("PI_API_KEY")
        self.wallet_seed = os.environ.get("PI_WALLET_SEED")
        self.network_passphrase = os.environ.get("PI_NETWORK_PASSPHRASE", "Pi Testnet")
        self.horizon_url = os.environ.get("PI_HORIZON_URL", "https://api.testnet.minepi.com")
        
        self.headers = {
            "Authorization": f"Key {self.api_key}"
        }

    def is_node_running(self):
        try:
            result = subprocess.run(["docker", "ps", "--filter", "name=pi-node", "--format", "{{.Status}}"], capture_output=True, text=True)
            return "Up" in result.stdout
        except:
            return False

    def is_docker_installed(self):
        try:
            subprocess.run(["docker", "--version"], capture_output=True, check=True)
            return True
        except:
            return False

    def install_docker(self):
        """Downloads and installs Docker Desktop silently."""
        installer_url = "https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe"
        temp_path = os.path.join(os.environ.get("TEMP", "C:\\Temp"), "DockerInstaller.exe")
        
        try:
            print(f"Downloading Docker Desktop from {installer_url}...")
            # Use PowerShell to download to handle potential SSL/TLS issues in standard requests
            download_cmd = f"Invoke-WebRequest -Uri '{installer_url}' -OutFile '{temp_path}'"
            subprocess.run(["powershell.exe", "-NoProfile", "-Command", download_cmd], check=True)
            
            print("Installing Docker Desktop (Silent)...")
            # --quiet: Silent install
            # --accept-license: Auto-accept the license
            # --backend=wsl-2: Ensure it uses the WSL2 backend
            install_cmd = f"Start-Process -FilePath '{temp_path}' -ArgumentList '--quiet', '--accept-license', '--backend=wsl-2' -Wait"
            subprocess.run(["powershell.exe", "-NoProfile", "-Command", install_cmd], check=True)
            
            os.remove(temp_path)
            return "Docker Desktop installed successfully. Please Note: You may need to RESTART your machine and launch Docker Desktop once manually."
        except Exception as e:
            return f"Failed to install Docker: {str(e)}"

@tool
def manage_pi_node(action: str) -> str:
    """Manage the Pi Network Node.
    Actions: 'start', 'stop', 'status', 'logs', 'install_requirements', 'install_docker'."""
    mgr = PiNetworkManager()
    try:
        if action == "install_docker":
            if mgr.is_docker_installed():
                return "Docker is already installed."
            return mgr.install_docker()

        if action == "install_requirements":
            # Enable WSL2 features via PowerShell (Admin required)
            cmds = [
                "dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart",
                "dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart"
            ]
            for cmd in cmds:
                subprocess.run(["powershell.exe", "-NoProfile", "-Command", cmd], check=True)
            return "WSL2 and VM Platform features enabled. Please RESTART your computer, then install Docker Desktop."

        if action == "start":
            # Open firewall ports
            subprocess.run(["powershell.exe", "-NoProfile", "-Command", "New-NetFirewallRule -DisplayName 'Pi Network Node' -Direction Inbound -LocalPort 31400-31409 -Protocol TCP -Action Allow"], capture_output=True)
            # Run container
            subprocess.run(["docker", "pull", "pinetwork2019/pinodedocker:latest"], check=True)
            subprocess.run(["docker", "run", "-d", "--name", "pi-node", "-p", "31400-31409:31400-31409", "pinetwork2019/pinodedocker:latest"], check=True)
            return "Pi Node container started successfully."

        if action == "stop":
            subprocess.run(["docker", "stop", "pi-node"], check=True)
            subprocess.run(["docker", "rm", "pi-node"], check=True)
            return "Pi Node container stopped and removed."

        if action == "status":
            result = subprocess.run(["docker", "inspect", "-f", "{{.State.Status}}", "pi-node"], capture_output=True, text=True)
            status = result.stdout.strip() if result.returncode == 0 else "Not Found"
            return f"Pi Node Status: {status}"

        if action == "logs":
            result = subprocess.run(["docker", "logs", "--tail", "50", "pi-node"], capture_output=True, text=True)
            return result.stdout

        return "Invalid action."
    except Exception as e:
        return f"Pi Node Error: {str(e)}"

@tool
def pi_blockchain_transfer(user_wallet: str, amount: float, memo: str) -> str:
    """Performs an App-to-User (A2U) transfer on the Pi Blockchain.
    Requires PI_WALLET_SEED and PI_API_KEY environment variables."""
    mgr = PiNetworkManager()
    if not mgr.wallet_seed or not mgr.api_key:
        return "Error: Pi Wallet Seed or API Key not configured."

    try:
        server = Server(mgr.horizon_url)
        source_keypair = Keypair.from_secret(mgr.wallet_seed)
        source_account = server.load_account(source_keypair.public_key)
        
        transaction = (
            TransactionBuilder(
                source_account=source_account,
                network_passphrase=mgr.network_passphrase,
                base_fee=100,
            )
            .add_text_memo(memo)
            .append_payment_op(user_wallet, Asset.native(), str(amount))
            .set_timeout(30)
            .build()
        )
        
        transaction.sign(source_keypair)
        response = server.submit_transaction(transaction)
        return f"Transfer Successful. Hash: {response.get('hash')}"
    except Exception as e:
        return f"Blockchain Error: {str(e)}"

@tool
def get_pi_user_info(access_token: str) -> str:
    """Verifies a Pi user and retrieves their info using their access token."""
    mgr = PiNetworkManager()
    headers = {"Authorization": f"Bearer {access_token}"}
    try:
        response = requests.get(f"{mgr.api_url}/me", headers=headers, timeout=10)
        response.raise_for_status()
        return json.dumps(response.json(), indent=2)
    except Exception as e:
        return f"Pi API Error: {str(e)}"

def get_pi_network_tools():
    return [manage_pi_node, pi_blockchain_transfer, get_pi_user_info]
