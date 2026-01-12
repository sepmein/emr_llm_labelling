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
    """OpenRouter LLM Provider"""

    def _initialize(self, **kwargs):
        """Initialize OpenRouter client"""
        api_key = kwargs.get('api_key') or os.getenv('OPENROUTER_API_KEY')
        base_url = kwargs.get('base_url') or os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')

        if not api_key:
            raise ValueError("OpenRouter API key is required")

        # Initialize OpenAI client with OpenRouter endpoint
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )

        # Patch with instructor for structured outputs
        self.instructor_client = instructor.from_openai(self.client)

        # Set default model if not provided
        if not self.model:
            self.model = os.getenv('DEFAULT_MODEL', 'anthropic/claude-3.5-sonnet')

    def complete(self, messages: list[dict], **kwargs) -> Any:
        """Standard completion without structured output"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            **kwargs
        )
        return response.choices[0].message.content
