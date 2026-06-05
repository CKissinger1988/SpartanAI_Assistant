import unittest
import os
import shutil
from pathlib import Path
from core.config import ConfigManager

class TestConfigManager(unittest.TestCase):
    def setUp(self):
        # Use a temporary directory for testing
        self.test_config_dir = Path("temp_test_config")
        if self.test_config_dir.exists():
            shutil.rmtree(self.test_config_dir)
        
        # Monkeypatch home directory for ConfigManager
        self.original_expanduser = os.path.expanduser
        os.path.expanduser = lambda x: str(self.test_config_dir) if x == "~/.spartanai" else self.original_expanduser(x)

    def tearDown(self):
        # Cleanup
        if self.test_config_dir.exists():
            shutil.rmtree(self.test_config_dir)
        os.path.expanduser = self.original_expanduser

    def test_init_creates_default_config(self):
        # ConfigManager uses os.path.expanduser("~/.spartanai") in __init__
        # but our monkeypatch should redirect it.
        # Wait, the __init__ call expansion happens inside the class.
        # Let's fix the class implementation to be more testable or ensure the patch works.
        
        manager = ConfigManager()
        self.assertTrue(manager.config_file.exists())
        self.assertEqual(manager.get("assistant_name"), "SpartanAI")
        self.assertEqual(manager.get("model_type"), "local")

    def test_set_and_get(self):
        manager = ConfigManager()
        manager.set("assistant_name", "TestSpartan")
        self.assertEqual(manager.get("assistant_name"), "TestSpartan")
        
        # Verify it persisted to file
        new_manager = ConfigManager()
        self.assertEqual(new_manager.get("assistant_name"), "TestSpartan")

if __name__ == "__main__":
    unittest.main()
