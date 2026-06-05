import subprocess
from langchain.tools import tool

@tool
def manage_windows_defender(action: str, target: str = "") -> str:
    """Manage Windows Defender. Requires Administrator privileges.
    Actions: 'quick_scan', 'full_scan', 'add_exclusion', 'remove_exclusion', 'status', 'update_signatures'."""
    try:
        if action == "status":
            cmd = "Get-MpComputerStatus | Select-Object -Property RealTimeProtectionEnabled, AntivirusEnabled, AMServiceEnabled, AntispywareEnabled, ComputerID, LastFullScanAge, LastQuickScanAge"
        elif action == "quick_scan":
            cmd = "Start-MpScan -ScanType QuickScan"
        elif action == "full_scan":
            cmd = "Start-MpScan -ScanType FullScan"
        elif action == "update_signatures":
            cmd = "Update-MpSignature"
        elif action == "add_exclusion" and target:
            cmd = f"Add-MpPreference -ExclusionPath '{target}'"
        elif action == "remove_exclusion" and target:
            cmd = f"Remove-MpPreference -ExclusionPath '{target}'"
        else:
            return f"Invalid action or missing target for action '{action}'."
            
        result = subprocess.run(["powershell.exe", "-NoProfile", "-Command", cmd], capture_output=True, text=True, check=True)
        return f"[Defender] Action '{action}' executed successfully.\n{result.stdout.strip()}"
    except subprocess.CalledProcessError as e:
        return f"[Defender] CLI Error: {e.stderr.strip() or 'Unknown error'}"
    except Exception as e:
        return f"[Defender] Exception: {str(e)}"

@tool
def manage_windows_firewall(action: str, rule_name: str = "", port: str = "", protocol: str = "TCP") -> str:
    """Manage Windows Firewall. Requires Administrator privileges.
    Actions: 'status', 'add_allow_rule', 'remove_rule', 'list_rules'."""
    try:
        if action == "status":
            cmd = "Get-NetFirewallProfile | Select-Object Name, Enabled"
        elif action == "list_rules":
            cmd = "Get-NetFirewallRule | Where-Object { $_.Enabled -eq 'True' } | Select-Object -First 20 DisplayName, Direction, Action"
        elif action == "add_allow_rule" and rule_name and port:
            cmd = f"New-NetFirewallRule -DisplayName '{rule_name}' -Direction Inbound -LocalPort {port} -Protocol {protocol} -Action Allow"
        elif action == "remove_rule" and rule_name:
            cmd = f"Remove-NetFirewallRule -DisplayName '{rule_name}'"
        else:
            return f"Invalid action or missing parameters for action '{action}'."

        result = subprocess.run(["powershell.exe", "-NoProfile", "-Command", cmd], capture_output=True, text=True, check=True)
        return f"[Firewall] Action '{action}' executed successfully.\n{result.stdout.strip()}"
    except subprocess.CalledProcessError as e:
        return f"[Firewall] CLI Error: {e.stderr.strip() or 'Unknown error'}"
    except Exception as e:
        return f"[Firewall] Exception: {str(e)}"

def get_security_admin_tools():
    return [manage_windows_defender, manage_windows_firewall]
