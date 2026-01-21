"""
OpenRouter Provider

Provides access to various LLM models through OpenRouter API.
Uses OpenAI-compatible interface with instructor integration.
"""

from typing import Any, Optional
import instructor
from openai import OpenAI
from .base import BaseLLMProvider
import os


class OpenRouterProvider(BaseLLMProvider):
    """
    OpenRouter LLM Provider
    
    Provides access to multiple LLM models through OpenRouter's unified API.
    Uses instructor for structured outputs with OpenAI-compatible interface.
    """

    def _initialize(self, **kwargs):
        """
        Initialize OpenRouter client with instructor integration.
        
        Args:
            **kwargs: May include:
                - api_key: OpenRouter API key (or use OPENROUTER_API_KEY env var)
                - base_url: OpenRouter base URL (defaults to official endpoint)
        """
        api_key = kwargs.get('api_key') or os.getenv('OPENROUTER_API_KEY')
        base_url = kwargs.get('base_url') or os.getenv(
            'OPENROUTER_BASE_URL', 
            'https://openrouter.ai/api/v1'
        )

        if not api_key:
            raise ValueError(
                "OpenRouter API key is required. "
                "Set OPENROUTER_API_KEY environment variable or pass api_key parameter."
            )

        # Initialize OpenAI client with OpenRouter endpoint
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )

        # Wrap with instructor for structured outputs
        # Uses OpenAI-compatible interface, so we use from_openai
        self.instructor_client = instructor.from_openai(
            self.client,
            mode=instructor.Mode.TOOLS  # OpenRouter supports function calling
        )

        # Set default model if not provided
        if not self.model:
            self.model = os.getenv('DEFAULT_MODEL', 'anthropic/claude-3.5-sonnet')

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
