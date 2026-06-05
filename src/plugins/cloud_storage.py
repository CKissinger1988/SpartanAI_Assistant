import os
import subprocess
import requests
import json
import msal
from langchain.tools import tool

class CloudSyncManager:
    def __init__(self):
        self.config_dir = os.path.expanduser("~/.spartanai/cloud")
        os.makedirs(self.config_dir, exist_ok=True)

    def get_onedrive_path(self):
        """Finds the local OneDrive path via environment variables or registry."""
        return os.environ.get("OneDrive") or os.path.expanduser("~/OneDrive")

    def run_rclone(self, command_args):
        """Executes rclone for Proton/Terabox if configured."""
        try:
            result = subprocess.run(["rclone"] + command_args, capture_output=True, text=True, check=True)
            return result.stdout
        except Exception as e:
            return f"Rclone Error: {str(e)}"

@tool
def sync_onedrive(local_path: str, action: str) -> str:
    """Syncs files with Microsoft OneDrive.
    Actions: 'upload', 'download', 'path'."""
    sync = CloudSyncManager()
    od_path = sync.get_onedrive_path()
    
    if action == "path":
        return f"Local OneDrive root: {od_path}"
    
    if not os.path.exists(local_path):
        return f"Error: Local path {local_path} not found."
        
    # Real-time production: move/copy to OneDrive folder
    target_filename = os.path.basename(local_path)
    target_path = os.path.join(od_path, target_filename)
    
    try:
        import shutil
        if action == "upload":
            shutil.copy2(local_path, target_path)
            return f"Successfully copied {local_path} to OneDrive: {target_path}"
        elif action == "download":
            shutil.copy2(target_path, local_path)
            return f"Successfully downloaded from OneDrive: {local_path}"
    except Exception as e:
        return f"OneDrive Error: {str(e)}"

@tool
def sync_proton_drive(local_path: str, remote_path: str, action: str) -> str:
    """Syncs files with Proton Drive using Rclone.
    Requires 'rclone' installed and a remote named 'proton' configured.
    Actions: 'upload' (copy to), 'download' (copy from), 'sync'."""
    sync = CloudSyncManager()
    
    if action == "upload":
        args = ["copy", local_path, f"proton:{remote_path}"]
    elif action == "download":
        args = ["copy", f"proton:{remote_path}", local_path]
    elif action == "sync":
        args = ["sync", local_path, f"proton:{remote_path}"]
    else:
        return "Invalid action."
        
    return sync.run_rclone(args)

@tool
def sync_terabox(local_path: str, remote_path: str, action: str) -> str:
    """Syncs files with Terabox using Rclone or native requests (requires ndus cookie).
    Actions: 'upload', 'download', 'ls'."""
    # Production fallback: Use Rclone if remote 'terabox' is configured
    sync = CloudSyncManager()
    if action == "ls":
        args = ["ls", f"terabox:{remote_path}"]
    elif action == "upload":
        args = ["copy", local_path, f"terabox:{remote_path}"]
    else:
        args = ["copy", f"terabox:{remote_path}", local_path]
        
    return sync.run_rclone(args)

def get_cloud_storage_tools():
    return [sync_onedrive, sync_proton_drive, sync_terabox]
