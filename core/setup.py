import os
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
import google.generativeai as genai

class Config:
    """Configuration class for the AI Video Generation system"""
    
    def __init__(self):
        self.google_api_key = os.environ.get("GOOGLE_API_KEY", "your_key_here")
        self.embedder_model = "all-MiniLM-L6-v2"
        self.llm_model = "gemini-1.5-flash"
        self.top_k_retrieval = 3
        self.video_quality = "-ql"  # low quality for faster rendering
        
class ModelManager:
    """Manages the initialization and configuration of AI models"""
    
    def __init__(self, config: Config):
        self.config = config
        self.embedder = None
        self.llm = None
        self._setup_models()
    
    def _setup_models(self):
        """Initialize the embedding model and LLM"""
        # Setup API key
        os.environ["GOOGLE_API_KEY"] = self.config.google_api_key
        
        # Initialize embedding model
        self.embedder = SentenceTransformer(self.config.embedder_model)
        
        # Initialize LLM
        genai.configure(api_key=self.config.google_api_key)
        self.llm = genai.GenerativeModel(self.config.llm_model)
    
    def get_embedder(self):
        """Get the sentence transformer model"""
        return self.embedder
    
    def get_llm(self):
        """Get the generative AI model"""
        return self.llm

def initialize_system():
    """Initialize the complete system with models and configuration"""
    config = Config()
    model_manager = ModelManager(config)
    return config, model_manager