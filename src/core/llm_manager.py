import os
from langchain_community.llms import Ollama
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from dotenv import load_dotenv

# Load environment variables (for API keys)
load_dotenv()

class LLMManager:
    """Manages the initialization of the underlying LLM."""
    
    def __init__(self, config_manager):
        self.config = config_manager
        
    def get_llm(self):
        model_type = self.config.get("model_type", "local")
        
        if model_type == "local":
            model_name = self.config.get("local_model", "llama3")
            # Using standard Ollama integration
            try:
                # We use Ollama for local models. Requires Ollama to be installed and running.
                return Ollama(model=model_name, temperature=0.2)
            except Exception as e:
                print(f"Failed to initialize local model {model_name}: {e}")
                return None
                
        elif model_type == "remote":
            provider = self.config.get("remote_provider", "openai")
            model_name = self.config.get("remote_model", "gpt-4o")
            
            if provider == "openai":
                api_key = os.environ.get("OPENAI_API_KEY")
                if not api_key:
                    raise ValueError("OPENAI_API_KEY environment variable not set.")
                return ChatOpenAI(model=model_name, temperature=0.2, api_key=api_key)
                
            elif provider == "anthropic":
                api_key = os.environ.get("ANTHROPIC_API_KEY")
                if not api_key:
                    raise ValueError("ANTHROPIC_API_KEY environment variable not set.")
                return ChatAnthropic(model=model_name, temperature=0.2, api_key=api_key)
            else:
                raise ValueError(f"Unknown remote provider: {provider}")
        else:
            raise ValueError(f"Unknown model_type: {model_type}")
