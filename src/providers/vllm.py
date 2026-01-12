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
    """vLLM Provider for self-hosted models"""

    def _initialize(self, **kwargs):
        """Initialize vLLM client"""
        base_url = kwargs.get('base_url') or os.getenv('VLLM_BASE_URL', 'http://localhost:8000/v1')
        api_key = kwargs.get('api_key') or os.getenv('VLLM_API_KEY', 'EMPTY')

        # Initialize OpenAI client with vLLM endpoint
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )

        # Patch with instructor for structured outputs
        self.instructor_client = instructor.from_openai(self.client)

        # Set default model if not provided
        if not self.model:
            self.model = kwargs.get('model', 'default')

    def complete(self, messages: list[dict], **kwargs) -> Any:
        """Standard completion without structured output"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            **kwargs
        )
        return response.choices[0].message.content
