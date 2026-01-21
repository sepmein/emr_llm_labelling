"""
vLLM Provider

Provides access to self-hosted models using vLLM server.
vLLM provides an OpenAI-compatible API interface.
"""

from typing import Any, Optional
import instructor
from openai import OpenAI
from .base import BaseLLMProvider
import os


class VLLMProvider(BaseLLMProvider):
    """
    vLLM Provider for self-hosted models
    
    Provides access to models running on a vLLM server.
    Uses instructor for structured outputs with OpenAI-compatible interface.
    """

    def _initialize(self, **kwargs):
        """
        Initialize vLLM client with instructor integration.
        
        Args:
            **kwargs: May include:
                - base_url: vLLM server base URL (or use VLLM_BASE_URL env var)
                - api_key: API key for vLLM (optional, defaults to 'EMPTY')
        """
        base_url = kwargs.get('base_url') or os.getenv(
            'VLLM_BASE_URL', 
            'http://localhost:8000/v1'
        )
        api_key = kwargs.get('api_key') or os.getenv('VLLM_API_KEY', 'EMPTY')

        # Initialize OpenAI client with vLLM endpoint
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )

        # Wrap with instructor for structured outputs
        # vLLM is OpenAI-compatible, so we use from_openai
        # Use JSON mode as vLLM may not support function calling
        self.instructor_client = instructor.from_openai(
            self.client,
            mode=instructor.Mode.JSON
        )

        # Set default model if not provided
        if not self.model:
            self.model = kwargs.get('model') or os.getenv('VLLM_MODEL', 'default')

    def _raw_complete(self, messages: list[dict], **kwargs) -> str:
        """
        Perform raw completion using OpenAI client.
        
        Args:
            messages: List of message dictionaries
            **kwargs: Additional arguments for chat completion
            
        Returns:
            String content of the completion
        """
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            **kwargs
        )
        return response.choices[0].message.content
