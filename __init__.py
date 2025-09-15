"""
AI Video Generation System

A modular system for generating educational videos using RAG (Retrieval-Augmented Generation)
and Manim for mathematical animations.

Modules:
    core: Configuration and model management
    services: RAG services for content retrieval and generation  
    generators: Video generation and rendering
    ingestion: Data ingestion and processing (expandable)
"""

__version__ = "1.0.0"
__author__ = "AI Video Generation Team"

# Import main components for easy access
from core import initialize_system
from services import RAGService
from generators import VideoGenerator

__all__ = [
    'initialize_system',
    'RAGService', 
    'VideoGenerator'
]