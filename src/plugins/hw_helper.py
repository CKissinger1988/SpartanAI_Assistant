import subprocess
import os
from pathlib import Path
from langchain.tools import tool

CSC_PATH = r"C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
CS_FILE = Path(__file__).parent / "spartan_helper.cs"
EXE_FILE = Path(__file__).parent / "spartan_helper.exe"

@tool
def compile_hw_helper() -> str:
    """Compiles the C# hardware helper sub-process for low-level OS access."""
    if not os.path.exists(CSC_PATH):
        return f"Error: C# compiler not found at {CSC_PATH}."
        
    try:
        result = subprocess.run(
            [CSC_PATH, f"/out:{EXE_FILE}", str(CS_FILE)],
            capture_output=True,
            text=True,
            check=True
        )
        return "Successfully compiled Spartan Hardware Helper (C#)."
    except subprocess.CalledProcessError as e:
        return f"Compilation failed: {e.stderr}"
    except Exception as e:
        return f"Error during compilation: {str(e)}"

@tool
def get_low_level_sys_info() -> str:
    """Runs the compiled C# helper to retrieve low-level system metrics."""
    if not EXE_FILE.exists():
        return "Error: Hardware helper not compiled. Please run 'compile_hw_helper' first."
        
    try:
        result = subprocess.run([str(EXE_FILE)], capture_output=True, text=True, check=True)
        return result.stdout.strip()
    except Exception as e:
        return f"Error running hardware helper: {str(e)}"

def get_hw_tools():
    return [compile_hw_helper, get_low_level_sys_info]
