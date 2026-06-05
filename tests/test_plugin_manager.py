import unittest
import os
import shutil
from pathlib import Path
from core.plugin_manager import PluginManager
from core.config import ConfigManager

class TestPluginManager(unittest.TestCase):
    def setUp(self):
        self.config = ConfigManager()
        self.manager = PluginManager(self.config)
        # Force a unique test directory
        self.manager.plugins_dir = Path("temp_test_plugins")
        if self.manager.plugins_dir.exists():
            shutil.rmtree(self.manager.plugins_dir)
        self.manager.plugins_dir.mkdir()

    def tearDown(self):
        if self.manager.plugins_dir.exists():
            shutil.rmtree(self.manager.plugins_dir)

    def test_create_scaffold(self):
        plugin_name = "test_scaffold"
        result = self.manager.create_plugin_scaffold(plugin_name, "Description")
        self.assertIn("Scaffolded new plugin", result)
        self.assertTrue((self.manager.plugins_dir / plugin_name / "main.py").exists())

    def test_load_external_tools(self):
        plugin_name = "test_load"
        self.manager.create_plugin_scaffold(plugin_name, "Test Load")
        
        # We need to ensure the parent package exists for relative imports if we were using them,
        # but here we use absolute paths in spec_from_file_location.
        
        tools = self.manager.load_external_tools()
        self.assertTrue(len(tools) > 0)
        tool_names = [t.name for t in tools]
        self.assertIn(f"{plugin_name}_example_tool", tool_names)

if __name__ == "__main__":
    unittest.main()
