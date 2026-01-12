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
    """Ollama Provider for local models"""

    def _initialize(self, **kwargs):
        """Initialize Ollama client"""
        base_url = kwargs.get('base_url') or os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')

        # Initialize Ollama client
        self.client = Client(host=base_url)

        # Patch with instructor for structured outputs
        self.instructor_client = instructor.from_ollama(
            client=self.client,
            mode=instructor.Mode.JSON
        )

        # Set default model if not provided
        if not self.model:
            self.model = kwargs.get('model', 'llama2')

    def complete(self, messages: list[dict], **kwargs) -> Any:
        """Standard completion without structured output"""
        response = self.client.chat(
            model=self.model,
            messages=messages,
            **kwargs
        )
        return response['message']['content']
