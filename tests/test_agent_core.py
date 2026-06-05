import unittest
from unittest.mock import MagicMock, patch
from backend.agent_loop import AgentCore

class TestAgentCore(unittest.TestCase):
    @patch('backend.agent_loop.ConfigManager')
    @patch('backend.agent_loop.LLMManager')
    @patch('backend.agent_loop.MemoryManager')
    @patch('backend.agent_loop.VoiceManager')
    @patch('backend.agent_loop.AgentExecutor')
    @patch('backend.agent_loop.create_react_agent')
    @patch('backend.agent_loop.get_os_tools', return_value=[])
    @patch('backend.agent_loop.get_browser_tools', return_value=[])
    @patch('backend.agent_loop.get_network_tools', return_value=[])
    @patch('backend.agent_loop.get_automation_tools', return_value=[])
    def test_initialization(self, *mocks):
        agent_core = AgentCore()
        self.assertIsNotNone(agent_core.llm_manager)
        self.assertIsNotNone(agent_core.memory_manager)

    @patch('backend.agent_loop.ConfigManager')
    @patch('backend.agent_loop.LLMManager')
    @patch('backend.agent_loop.MemoryManager')
    @patch('backend.agent_loop.VoiceManager')
    @patch('backend.agent_loop.AgentExecutor')
    def test_process_input(self, mock_executor, mock_voice, mock_memory, mock_llm, mock_config):
        # Setup mocks
        agent_core = AgentCore()
        # The executor is now a mock
        agent_core.agent_executor.invoke.return_value = {"output": "Mock Response"}
        
        mock_memory_instance = mock_memory.return_value
        
        response = agent_core.process_input("Hello")
        
        self.assertEqual(response, "Mock Response")
        agent_core.agent_executor.invoke.assert_called_once()
        mock_memory_instance.add_to_long_term_memory.assert_any_call("Hello", {"role": "user"})
        mock_memory_instance.add_to_long_term_memory.assert_any_call("Mock Response", {"role": "assistant"})

if __name__ == "__main__":
    unittest.main()
