"""
Base LLM Provider

Abstract base class for all LLM providers with instructor integration.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional, Type
from pydantic import BaseModel


class BaseLLMProvider(ABC):
    """Base class for all LLM providers with instructor integration"""

    def __init__(self, model: Optional[str] = None, max_retries: int = 3, **kwargs):
        """
        Initialize the provider.

        Args:
            model: Model name to use
            max_retries: Maximum number of retries for structured completion
            **kwargs: Provider-specific arguments
        """
        self.model = model
        self.max_retries = max_retries
        self.client = None
        self.instructor_client = None
        self._initialize(**kwargs)

    @abstractmethod
    def _initialize(self, **kwargs):
        """
        Initialize the provider-specific client and instructor client.
        
        This method should:
        1. Initialize the underlying LLM client
        2. Wrap it with instructor using the appropriate from_* method
        3. Store both self.client and self.instructor_client
        """
        pass

    def complete(self, messages: list[dict], **kwargs) -> str:
        """
        Standard completion without structured output.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            **kwargs: Additional arguments for the LLM
            
        Returns:
            String content of the completion
        """
        if not self.client:
            raise ValueError("Client not initialized")
        
        # This should be implemented by subclasses if they need custom behavior
        # Otherwise, use the instructor client's raw completion
        return self._raw_complete(messages, **kwargs)

    @abstractmethod
    def _raw_complete(self, messages: list[dict], **kwargs) -> str:
        """
        Perform raw completion without structured output.
        
        Subclasses should implement this to use their native client.
        """
        pass

    def structured_complete(
        self,
        messages: list[dict],
        response_model: Type[BaseModel],
        max_retries: Optional[int] = None,
        **kwargs
    ) -> BaseModel:
        """
        Structured completion using instructor with automatic validation and retries.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            response_model: Pydantic model class for structured output
            max_retries: Override default max_retries for this call
            **kwargs: Additional arguments for the LLM (temperature, etc.)
            
        Returns:
            Validated instance of response_model
            
        Raises:
            ValueError: If instructor client is not initialized
        """
        if not self.instructor_client:
            raise ValueError("Instructor client not initialized. Ensure _initialize() sets self.instructor_client")

        retries = max_retries if max_retries is not None else self.max_retries

        return self.instructor_client.chat.completions.create(
            model=self.model,
            messages=messages,
            response_model=response_model,
            max_retries=retries,
            **kwargs
        )
