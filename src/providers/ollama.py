"""
Ollama Provider

Provides access to local models using Ollama.
Uses instructor's Ollama integration for structured outputs.
"""

from typing import Any, Optional
import instructor
from ollama import Client
from .base import BaseLLMProvider
import os


class OllamaProvider(BaseLLMProvider):
    """
    Ollama Provider for local models
    
    Provides access to models running locally via Ollama.
    Uses instructor's native Ollama integration for structured outputs.
    """

    def _initialize(self, **kwargs):
        """
        Initialize Ollama client with instructor integration.
        
        Args:
            **kwargs: May include:
                - base_url: Ollama server base URL (or use OLLAMA_BASE_URL env var)
        """
        base_url = kwargs.get('base_url') or os.getenv(
            'OLLAMA_BASE_URL', 
            'http://localhost:11434'
        )

        # Initialize Ollama client
        self.client = Client(host=base_url)

        # Wrap with instructor for structured outputs
        # Use JSON mode for Ollama as it doesn't support function calling
        self.instructor_client = instructor.from_ollama(
            client=self.client,
            mode=instructor.Mode.JSON
        )

        # Set default model if not provided
        if not self.model:
            self.model = kwargs.get('model') or os.getenv('OLLAMA_MODEL', 'llama2')

    def _raw_complete(self, messages: list[dict], **kwargs) -> str:
        """
        Perform raw completion using Ollama client.
        
        Args:
            messages: List of message dictionaries
            **kwargs: Additional arguments for chat completion
            
        Returns:
            String content of the completion
        """
        # Convert messages format for Ollama
        # Ollama expects messages in a specific format
        ollama_messages = [
            {"role": msg["role"], "content": msg["content"]}
            for msg in messages
        ]
        
        response = self.client.chat(
            model=self.model,
            messages=ollama_messages,
            **kwargs
        )
        return response['message']['content']
