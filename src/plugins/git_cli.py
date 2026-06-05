import subprocess
from langchain.tools import tool

@tool
def execute_git_command(command: str) -> str:
    """Executes a git command in the current workspace.
    Example: 'git status', 'git add .', 'git commit -m "message"'."""
    try:
        if not command.startswith("git "):
            command = "git " + command
            
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            return result.stdout.strip() if result.stdout else "Git command executed successfully."
        else:
            return f"Git Error ({result.returncode}): {result.stderr.strip()}"
    except subprocess.TimeoutExpired:
        return "Error: Git command timed out."
    except Exception as e:
        return f"Error executing git command: {str(e)}"

def get_git_tools():
    return [execute_git_command]
