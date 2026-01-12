"""
Tests for LLM providers
"""

import pytest
from src.providers import ProviderFactory, OpenRouterProvider, VLLMProvider, OllamaProvider


def test_provider_factory_list():
    """Test listing available providers"""
    providers = ProviderFactory.list_providers()
    assert 'openrouter' in providers
    assert 'vllm' in providers
    assert 'ollama' in providers


def test_provider_factory_invalid():
    """Test creating invalid provider"""
    with pytest.raises(ValueError):
        ProviderFactory.create('invalid_provider')


def test_openrouter_provider_init():
    """Test OpenRouter provider initialization"""
    # This will fail without API key, which is expected
    with pytest.raises(ValueError, match="API key is required"):
        OpenRouterProvider()


# Add more tests as needed
