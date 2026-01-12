"""
Base LLM Provider

Abstract base class for all LLM providers.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional, Type
from pydantic import BaseModel


class BaseLLMProvider(ABC):
    """Base class for all LLM providers"""

    def __init__(self, model: Optional[str] = None, **kwargs):
        self.model = model
        self.client = None
        self.instructor_client = None
        self._initialize(**kwargs)

    @abstractmethod
    def _initialize(self, **kwargs):
        """Initialize the provider-specific client"""
        pass

    @abstractmethod
    def complete(self, messages: list[dict], **kwargs) -> Any:
        """Standard completion without structured output"""
        pass

    def structured_complete(
        self,
        messages: list[dict],
        response_model: Type[BaseModel],
        **kwargs
    ) -> BaseModel:
        """Structured completion using instructor"""
        if not self.instructor_client:
            raise ValueError("Instructor client not initialized")

        return self.instructor_client.chat.completions.create(
            model=self.model,
            messages=messages,
            response_model=response_model,
            **kwargs
        )
