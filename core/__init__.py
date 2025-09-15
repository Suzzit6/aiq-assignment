"""
Core module for AI Video Generation system.
Contains configuration and model management components.
"""

from .setup import Config, ModelManager, initialize_system

__all__ = [
    'Config',
    'ModelManager', 
    'initialize_system'
]