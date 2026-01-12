"""
Provider Factory

Factory for creating LLM provider instances.
"""

from typing import Optional
from .base import BaseLLMProvider
from .openrouter import OpenRouterProvider
from .vllm import VLLMProvider
from .ollama import OllamaProvider
import os


class ProviderFactory:
    """Factory for creating LLM provider instances"""

    _providers = {
        'openrouter': OpenRouterProvider,
        'vllm': VLLMProvider,
        'ollama': OllamaProvider,
    }

    @classmethod
    def create(
        cls,
        provider_name: Optional[str] = None,
        model: Optional[str] = None,
        **kwargs
    ) -> BaseLLMProvider:
        """
        Create an LLM provider instance.

        Args:
            provider_name: Name of the provider ('openrouter', 'vllm', 'ollama')
            model: Model name to use
            **kwargs: Additional provider-specific arguments

        Returns:
            BaseLLMProvider instance

        Raises:
            ValueError: If provider name is invalid
        """
        if not provider_name:
            provider_name = os.getenv('DEFAULT_PROVIDER', 'openrouter')

        provider_name = provider_name.lower()

        if provider_name not in cls._providers:
            raise ValueError(
                f"Unknown provider: {provider_name}. "
                f"Available providers: {', '.join(cls._providers.keys())}"
            )

        provider_class = cls._providers[provider_name]
        return provider_class(model=model, **kwargs)

    @classmethod
    def list_providers(cls) -> list[str]:
        """List all available providers"""
        return list(cls._providers.keys())
