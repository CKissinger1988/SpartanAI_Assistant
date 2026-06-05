import unittest
from unittest.mock import MagicMock, patch
from core.llm_manager import LLMManager
from core.config import ConfigManager

class TestLLMManager(unittest.TestCase):
    def setUp(self):
        self.config = MagicMock(spec=ConfigManager)

    @patch('core.llm_manager.Ollama')
    def test_get_llm_local(self, mock_ollama):
        self.config.get.side_effect = lambda k, d=None: "local" if k == "model_type" else "llama3" if k == "local_model" else d
        
        manager = LLMManager(self.config)
        llm = manager.get_llm()
        
        self.assertIsNotNone(llm)
        mock_ollama.assert_called_once_with(model="llama3", temperature=0.2)

    @patch('core.llm_manager.ChatOpenAI')
    @patch.dict('os.environ', {'OPENAI_API_KEY': 'test_key'})
    def test_get_llm_remote_openai(self, mock_openai):
        def config_get(key, default=None):
            if key == "model_type": return "remote"
            if key == "remote_provider": return "openai"
            if key == "remote_model": return "gpt-4o"
            return default
            
        self.config.get.side_effect = config_get
        
        manager = LLMManager(self.config)
        llm = manager.get_llm()
        
        self.assertIsNotNone(llm)
        mock_openai.assert_called_once_with(model="gpt-4o", temperature=0.2, api_key="test_key")

if __name__ == "__main__":
    unittest.main()
