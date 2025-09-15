import json
import faiss
import numpy as np
from typing import List, Optional, Dict, Any

class RAGService:
    """Retrieval-Augmented Generation service for educational content"""
    
    def __init__(self, embedder, llm, config):
        self.embedder = embedder
        self.llm = llm
        self.config = config
        self.documents = []
        self.index = None
        self._initialize_with_sample_data()
    
    def _initialize_with_sample_data(self):
        """Initialize with sample educational content"""
        self.documents = [
            "Gradient descent is an optimization algorithm used to minimize loss functions.",
            "It works by taking steps proportional to the negative of the gradient.",
            "Backpropagation computes gradients in neural networks.",
            "Learning rate controls the step size in gradient descent.",
            "Neural networks consist of interconnected layers of neurons.",
            "Activation functions introduce non-linearity to neural networks.",
            "Overfitting occurs when a model learns training data too specifically.",
            "Regularization techniques help prevent overfitting in machine learning models."
        ]
        self._build_index()
    
    def _build_index(self):
        """Build FAISS index from documents"""
        if not self.documents:
            raise ValueError("No documents available for indexing")
        
        embeddings = self.embedder.encode(self.documents, convert_to_numpy=True)
        dim = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dim)
        self.index.add(embeddings)
    
    def add_documents(self, new_documents: List[str]):
        """Add new documents to the corpus and rebuild index"""
        self.documents.extend(new_documents)
        self._build_index()
    
    def retrieve_context(self, question: str, top_k: Optional[int] = None) -> str:
        """Retrieve relevant context for a given question"""
        if top_k is None:
            top_k = self.config.top_k_retrieval
        
        if self.index is None:
            raise ValueError("Index not built. Call _build_index() first.")
        
        q_emb = self.embedder.encode([question], convert_to_numpy=True)
        D, I = self.index.search(q_emb, top_k)
        context = "\n".join([self.documents[i] for i in I[0]])
        return context
    
    def generate_slide_json(self, question: str, top_k: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """Generate slide JSON from a question using RAG"""
        try:
            context = self.retrieve_context(question, top_k)
            
            prompt = f"""
You are an educational video assistant. 
Given the context, generate a JSON with 3-4 slides and a narration.
Each slide must have: id, title, elements (list of text/math), and visual_hint.

Return ONLY valid JSON, no markdown.

Structure:
{{
    "slides": [
        {{
            "id": 1,
            "title": "Slide Title",
            "elements": [
                {{"kind": "text", "text": "Educational content"}},
                {{"kind": "math", "latex": "mathematical_expression"}}
            ],
            "visual_hint": "description of visual elements"
        }}
    ],
    "narration": "Overall narration script"
}}

Context:
{context}

Question: {question}
"""
            
            response = self.llm.generate_content(prompt)
            return json.loads(response.text)
            
        except json.JSONDecodeError as e:
            print(f"Error parsing JSON: {e}")
            print(f"Raw response: {response.text}")
            return None
        except Exception as e:
            print(f"Error generating slide JSON: {e}")
            return None
    
    def get_document_count(self) -> int:
        """Get the number of documents in the corpus"""
        return len(self.documents)
    
    def search_documents(self, query: str, top_k: int = 5) -> List[tuple]:
        """Search documents and return results with scores"""
        if self.index is None:
            raise ValueError("Index not built. Call _build_index() first.")
        
        q_emb = self.embedder.encode([query], convert_to_numpy=True)
        distances, indices = self.index.search(q_emb, top_k)
        
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < len(self.documents):
                results.append((self.documents[idx], distance, idx))
        
        return results