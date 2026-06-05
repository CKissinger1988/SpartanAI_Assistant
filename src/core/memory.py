import os
from pathlib import Path
from langchain.memory import ConversationBufferWindowMemory
import chromadb

class MemoryManager:
    """Manages short-term conversation memory and long-term vector memory."""
    
    def __init__(self):
        self.memory_dir = Path(os.path.expanduser("~/.spartanai/memory"))
        self._ensure_memory_exists()
        
        # Short-term memory (in-RAM, rolling window)
        self.conversation_memory = ConversationBufferWindowMemory(
            memory_key="chat_history",
            k=10, # Keep last 10 interactions
            return_messages=True
        )
        
        # Long-term memory (ChromaDB Vector Store)
        # Note: In a production app, we'd use embeddings to store and retrieve.
        # This is the initialization placeholder.
        try:
            self.chroma_client = chromadb.PersistentClient(path=str(self.memory_dir))
            self.collection = self.chroma_client.get_or_create_collection(name="spartan_memory")
        except Exception as e:
            print(f"Warning: Could not initialize ChromaDB: {e}")
            self.chroma_client = None
            self.collection = None

    def _ensure_memory_exists(self):
        if not self.memory_dir.exists():
            self.memory_dir.mkdir(parents=True, exist_ok=True)
            
    def get_conversation_memory(self):
        return self.conversation_memory
        
    def add_to_long_term_memory(self, text: str, metadata: dict = None):
        """Adds text to the persistent vector database."""
        if not self.collection:
            return
            
        import uuid
        doc_id = str(uuid.uuid4())
        
        try:
            self.collection.add(
                documents=[text],
                metadatas=[metadata] if metadata else [{"source": "user_input"}],
                ids=[doc_id]
            )
        except Exception as e:
            print(f"Error saving to long-term memory: {e}")
            
    def search_long_term_memory(self, query: str, n_results: int = 3):
        """Searches the persistent vector database."""
        if not self.collection:
            return []
            
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            return results['documents'][0] if results['documents'] else []
        except Exception as e:
            print(f"Error searching long-term memory: {e}")
            return []
