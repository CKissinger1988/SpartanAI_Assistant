import time
import queue
import threading
import os
from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate

from core.config import ConfigManager
from core.llm_manager import LLMManager
from core.memory import MemoryManager
from core.voice import VoiceManager

from plugins.os_control import get_os_tools
from plugins.browser import get_browser_tools
from plugins.network import get_network_tools
from plugins.software_automation import get_automation_tools
from plugins.git_cli import get_git_tools
from plugins.cloud_storage import get_cloud_storage_tools
from plugins.security_admin import get_security_admin_tools
from plugins.google_suite import get_google_suite_tools
from plugins.smart_home import get_smart_home_tools
from plugins.hw_helper import get_hw_tools
from plugins.setup_wizard import get_setup_tools
from core.plugin_manager import PluginManager, get_plugin_management_tools

class AgentCore:
    def __init__(self):
        self.message_queue = queue.Queue()
        self.is_running = False
        
        # Core components
        self.config = None
        self.llm_manager = None
        self.memory_manager = None
        self.voice_manager = None
        self.plugin_manager = None
        self.agent_executor = None
        
        self._initialize_core()

    def _initialize_core(self):
        """Initializes the core components."""
        print("Initializing SpartanAI Core Components...")
        
        self.config = ConfigManager()
        
        # Load environment variables from config for production integrations
        smarthome_config = self.config.get("smarthome")
        if smarthome_config and isinstance(smarthome_config, dict):
            os.environ["HASS_URL"] = str(smarthome_config.get("url", ""))
            os.environ["HASS_TOKEN"] = str(smarthome_config.get("token", ""))
            
        self.llm_manager = LLMManager(self.config)
        self.memory_manager = MemoryManager()
        self.voice_manager = VoiceManager(self.config)
        self.plugin_manager = PluginManager(self.config)
        
        llm = self.llm_manager.get_llm()
        
        if not llm:
            print("Warning: LLM could not be initialized. Please check config and providers.")
            return

        # Load tools
        tools = []
        tools.extend(get_os_tools())
        tools.extend(get_browser_tools())
        tools.extend(get_network_tools())
        tools.extend(get_automation_tools())
        tools.extend(get_git_tools())
        tools.extend(get_cloud_storage_tools())
        tools.extend(get_security_admin_tools())
        tools.extend(get_google_suite_tools())
        tools.extend(get_smart_home_tools())
        tools.extend(get_hw_tools())
        tools.extend(get_setup_tools())
        tools.extend(get_pi_network_tools())
        
        # Load external plugins
        tools.extend(self.plugin_manager.load_external_tools())
        
        # Add plugin management tools
        tools.extend(get_plugin_management_tools())
        
        # Set up the prompt template for ReAct
        # We inject the persona from the config
        persona = self.config.get("persona", "You are a helpful AI assistant.")
        name = self.config.get("assistant_name", "SpartanAI")
        
        template = f"""{persona}
Your name is {name}.

You have access to the following tools:

{{tools}}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{{tool_names}}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Previous conversation history:
{{chat_history}}

Question: {{input}}
Thought: {{agent_scratchpad}}"""

        prompt = PromptTemplate.from_template(template)
        
        # Create the agent
        agent = create_react_agent(llm, tools, prompt)
        
        # Create the executor
        self.agent_executor = AgentExecutor(
            agent=agent, 
            tools=tools, 
            memory=self.memory_manager.get_conversation_memory(),
            verbose=True,
            handle_parsing_errors=True
        )
        
        print("Initialization complete. SpartanAI is ready.")

    def run(self):
        """The main loop for the backend agent."""
        self.is_running = True
        while self.is_running:
            try:
                # Wait for messages from the UI or external triggers
                # timeout ensures we can cleanly exit
                message = self.message_queue.get(timeout=1.0)
                self._handle_internal_message(message)
            except queue.Empty:
                pass
            except Exception as e:
                print(f"Error in AgentCore loop: {e}")

    def _handle_internal_message(self, message):
        """Handle internal events."""
        pass

    def process_input(self, text: str) -> str:
        """
        Entry point for user queries from the UI.
        Invokes the LangChain agent with the user's input.
        """
        if not self.agent_executor:
            return "Error: Agent executor is not initialized. Please check backend configuration."
            
        try:
            # Save to long term memory for future context retrieval
            self.memory_manager.add_to_long_term_memory(text, {"role": "user"})
            
            # The memory handles chat history automatically
            response = self.agent_executor.invoke({"input": text})
            answer = response.get("output", "I could not generate an answer.")
            
            self.memory_manager.add_to_long_term_memory(answer, {"role": "assistant"})
            
            # Trigger voice synthesis in background if enabled
            if self.config.get("voice", {}).get("enabled", False):
                threading.Thread(target=self.voice_manager.speak, args=(answer,), daemon=True).start()
                
            return answer
        except Exception as e:
            error_msg = f"An error occurred during processing: {str(e)}"
            print(error_msg)
            return error_msg
r_msg
