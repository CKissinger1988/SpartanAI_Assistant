import os
import subprocess
from langchain.tools import tool

@tool
def execute_powershell(command: str) -> str:
    """Executes a PowerShell command on the Windows host OS and returns the output. 
    Use this to control the OS, manage files, check system status, or run scripts.
    Ensure commands are safe before executing."""
    try:
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            return result.stdout.strip() if result.stdout else "Command executed successfully (no output)."
        else:
            return f"Error ({result.returncode}): {result.stderr.strip()}"
    except subprocess.TimeoutExpired:
        return "Error: Command execution timed out after 30 seconds."
    except Exception as e:
        return f"Error executing command: {str(e)}"

@tool
def open_application(app_name: str) -> str:
    """Opens a standard Windows application by name (e.g., 'notepad', 'calc', 'msedge')."""
    try:
        # We use powershell Start-Process so it detaches
        subprocess.Popen(["powershell.exe", "-NoProfile", "-Command", f"Start-Process {app_name}"])
        return f"Successfully issued command to open {app_name}."
    except Exception as e:
        return f"Failed to open application: {str(e)}"

def get_os_tools():
    """Returns a list of tools for OS control."""
    return [execute_powershell, open_application]
