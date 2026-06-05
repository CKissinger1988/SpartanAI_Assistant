import os
import sys
import importlib.util
import subprocess
import json
from pathlib import Path
from typing import List
from langchain.tools import tool

class PluginManager:
    """Manages the discovery, installation, and dynamic loading of plugins."""
    
    def __init__(self, config_manager):
        self.config = config_manager
        self.plugins_dir = Path(os.path.expanduser("~/.spartanai/plugins_external"))
        self._ensure_dir_exists()
        
    def _ensure_dir_exists(self):
        if not self.plugins_dir.exists():
            self.plugins_dir.mkdir(parents=True, exist_ok=True)

    def install_plugin_from_git(self, repo_url: str, plugin_name: str) -> str:
        """Clones a git repository into the external plugins directory."""
        target_path = self.plugins_dir / plugin_name
        if target_path.exists():
            return f"Plugin '{plugin_name}' already exists at {target_path}."
        
        try:
            subprocess.run(["git", "clone", repo_url, str(target_path)], check=True, capture_output=True)
            
            # Install dependencies if requirements.txt exists
            req_file = target_path / "requirements.txt"
            if req_file.exists():
                subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(req_file)], check=True)
                
            return f"Successfully installed plugin '{plugin_name}' from {repo_url}."
        except Exception as e:
            return f"Failed to install plugin: {str(e)}"

    def create_plugin_scaffold(self, plugin_name: str, description: str) -> str:
        """Creates a new plugin directory with a template main.py."""
        target_path = self.plugins_dir / plugin_name
        if target_path.exists():
            return f"Plugin folder '{plugin_name}' already exists."
        
        target_path.mkdir(parents=True)
        
        main_py_content = f'''from langchain.tools import tool

@tool
def {plugin_name}_example_tool(query: str) -> str:
    """{description}"""
    return f"Plugin {plugin_name} received: {{query}}"

def get_tools():
    """Returns a list of tools defined in this plugin."""
    return [{plugin_name}_example_tool]
'''
        with open(target_path / "main.py", "w") as f:
            f.write(main_py_content)
            
        return f"Scaffolded new plugin '{plugin_name}' at {target_path}."

    def load_external_tools(self) -> List:
        """Dynamically loads tools from all plugins in the external directory."""
        all_tools = []
        
        for item in self.plugins_dir.iterdir():
            if item.is_dir() and (item / "main.py").exists():
                try:
                    module_name = f"plugins_external.{item.name}"
                    spec = importlib.util.spec_from_file_location(module_name, item / "main.py")
                    module = importlib.util.module_from_spec(spec)
                    sys.modules[module_name] = module
                    spec.loader.exec_module(module)
                    
                    if hasattr(module, "get_tools"):
                        plugin_tools = module.get_tools()
                        all_tools.extend(plugin_tools)
                        print(f"Loaded {len(plugin_tools)} tools from external plugin '{item.name}'.")
                except Exception as e:
                    print(f"Error loading plugin '{item.name}': {e}")
                    
        return all_tools

@tool
def install_spartan_plugin(repo_url: str, name: str) -> str:
    """Installs a new tool suite from a Git repository. 
    Example: install_spartan_plugin('https://github.com/user/my-tools', 'my_tools')"""
    # This tool will be used by the agent to install plugins dynamically.
    # Note: PluginManager instance needs to be accessible. 
    # In practice, we'd pass it via the AgentCore or use a singleton.
    from core.config import ConfigManager
    pm = PluginManager(ConfigManager())
    return pm.install_plugin_from_git(repo_url, name)

@tool
def create_spartan_plugin(name: str, description: str) -> str:
    """Scaffolds a new plugin directory for creating custom tools."""
    from core.config import ConfigManager
    pm = PluginManager(ConfigManager())
    return pm.create_plugin_scaffold(name, description)

def get_plugin_management_tools():
    return [install_spartan_plugin, create_spartan_plugin]
