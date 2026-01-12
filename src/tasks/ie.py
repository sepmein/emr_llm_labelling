"""
Information Extraction (IE) Task

Uses LLM with instructor framework to extract structured information from EMR text.
"""

from typing import Type, List, Optional, Dict, Any
from pydantic import BaseModel
from ..providers import BaseLLMProvider


class IETask:
    """Information Extraction task using LLM"""

    def __init__(self, provider: BaseLLMProvider):
        """
        Initialize IE task.

        Args:
            provider: LLM provider instance
        """
        self.provider = provider

    def extract_information(
        self,
        text: str,
        schema: Type[BaseModel],
        instructions: Optional[str] = None,
        **kwargs
    ) -> BaseModel:
        """
        Extract structured information from text according to a schema.

        Args:
            text: Input text to process
            schema: Pydantic model defining the structure to extract
            instructions: Optional custom instructions for extraction
            **kwargs: Additional arguments for the LLM

        Returns:
            Instance of the schema model with extracted data
        """
        system_content = instructions or f"""You are an expert at extracting structured information from medical records.
Extract information according to the provided schema. Be accurate and only extract information that is explicitly stated in the text."""

        messages = [
            {
                "role": "system",
                "content": system_content
            },
            {
                "role": "user",
                "content": f"Extract structured information from the following text:\n\n{text}"
            }
        ]

        result = self.provider.structured_complete(
            messages=messages,
            response_model=schema,
            **kwargs
        )

        return result

    def batch_extract(
        self,
        texts: List[str],
        schema: Type[BaseModel],
        instructions: Optional[str] = None,
        **kwargs
    ) -> List[BaseModel]:
        """
        Extract information from multiple texts.

        Args:
            texts: List of input texts
            schema: Pydantic model defining the structure to extract
            instructions: Optional custom instructions for extraction
            **kwargs: Additional arguments for the LLM

        Returns:
            List of schema model instances with extracted data
        """
        return [
            self.extract_information(text, schema, instructions, **kwargs)
            for text in texts
        ]

    def extract_with_context(
        self,
        text: str,
        schema: Type[BaseModel],
        context: Dict[str, Any],
        instructions: Optional[str] = None,
        **kwargs
    ) -> BaseModel:
        """
        Extract information with additional context.

        Args:
            text: Input text to process
            schema: Pydantic model defining the structure to extract
            context: Additional context information (e.g., patient history, previous records)
            instructions: Optional custom instructions for extraction
            **kwargs: Additional arguments for the LLM

        Returns:
            Instance of the schema model with extracted data
        """
        system_content = instructions or f"""You are an expert at extracting structured information from medical records.
Extract information according to the provided schema. Be accurate and only extract information that is explicitly stated in the text.
Use the provided context to inform your extraction but do not infer information not present in the text."""

        context_str = "\n".join([f"{k}: {v}" for k, v in context.items()])

        messages = [
            {
                "role": "system",
                "content": system_content
            },
            {
                "role": "user",
                "content": f"""Context:
{context_str}

Extract structured information from the following text:

{text}"""
            }
        ]

        result = self.provider.structured_complete(
            messages=messages,
            response_model=schema,
            **kwargs
        )

        return result
