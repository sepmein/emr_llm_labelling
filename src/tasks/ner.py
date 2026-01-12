"""
Named Entity Recognition (NER) Task

Uses LLM with instructor framework to extract named entities from EMR text.
"""

from typing import List, Optional
from ..providers import BaseLLMProvider
from ..models import NERResult, Entity


class NERTask:
    """Named Entity Recognition task using LLM"""

    def __init__(self, provider: BaseLLMProvider, entity_types: Optional[List[str]] = None):
        """
        Initialize NER task.

        Args:
            provider: LLM provider instance
            entity_types: List of entity types to extract (e.g., ['PERSON', 'MEDICATION', 'CONDITION'])
        """
        self.provider = provider
        self.entity_types = entity_types or [
            'PERSON',
            'MEDICATION',
            'CONDITION',
            'PROCEDURE',
            'DATE',
            'DOSAGE',
            'SYMPTOM'
        ]

    def extract_entities(self, text: str, **kwargs) -> NERResult:
        """
        Extract named entities from text.

        Args:
            text: Input text to process
            **kwargs: Additional arguments for the LLM

        Returns:
            NERResult with extracted entities
        """
        entity_types_str = ", ".join(self.entity_types)

        messages = [
            {
                "role": "system",
                "content": f"""You are an expert at extracting named entities from medical records.
Extract all entities of the following types: {entity_types_str}.
For each entity, provide the exact text, its label, and its position in the text."""
            },
            {
                "role": "user",
                "content": f"Extract named entities from the following text:\n\n{text}"
            }
        ]

        result = self.provider.structured_complete(
            messages=messages,
            response_model=NERResult,
            **kwargs
        )

        return result

    def batch_extract(self, texts: List[str], **kwargs) -> List[NERResult]:
        """
        Extract entities from multiple texts.

        Args:
            texts: List of input texts
            **kwargs: Additional arguments for the LLM

        Returns:
            List of NERResult objects
        """
        return [self.extract_entities(text, **kwargs) for text in texts]
