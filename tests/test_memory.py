import unittest
import os
import shutil
from pathlib import Path
from core.memory import MemoryManager

class TestMemoryManager(unittest.TestCase):
    def setUp(self):
        # Use a unique temporary directory for each test
        import uuid
        self.test_memory_dir = Path(f"temp_test_memory_{uuid.uuid4()}")
        if not self.test_memory_dir.exists():
            self.test_memory_dir.mkdir(parents=True, exist_ok=True)
        
        # Monkeypatch home directory
        self.original_expanduser = os.path.expanduser
        os.path.expanduser = lambda x: str(self.test_memory_dir) if x == "~/.spartanai/memory" else self.original_expanduser(x)

    def tearDown(self):
        # Cleanup
        os.path.expanduser = self.original_expanduser
        try:
            if self.test_memory_dir.exists():
                shutil.rmtree(self.test_memory_dir)
        except PermissionError:
            pass

    def test_short_term_memory(self):
        manager = MemoryManager()
        memory = manager.get_conversation_memory()
        memory.save_context({"input": "Hi"}, {"output": "Hello"})
        
        history = memory.load_memory_variables({})
        self.assertIn("chat_history", history)
        self.assertEqual(len(history["chat_history"]), 2) # [HumanMessage, AIMessage]

    def test_long_term_memory(self):
        # This tests ChromaDB interaction
        manager = MemoryManager()
        if not manager.collection:
            self.skipTest("ChromaDB not initialized")
            
        manager.add_to_long_term_memory("This is a test document", {"source": "test"})
        results = manager.search_long_term_memory("test document")
        
        self.assertTrue(len(results) > 0)
        self.assertIn("test document", results[0])

if __name__ == "__main__":
    unittest.main()
