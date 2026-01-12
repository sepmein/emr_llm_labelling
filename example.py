"""
Example usage of the EMR LLM Labelling system
"""

from src.providers import ProviderFactory
from src.tasks.ner import NERTask
from src.tasks.ie import IETask
from src.models import MedicalCondition, Medication
from pydantic import BaseModel, Field
from typing import List


# Example 1: Named Entity Recognition
def example_ner():
    """Example of using NER task"""
    print("=== NER Example ===\n")

    # Create provider
    provider = ProviderFactory.create(
        provider_name='openrouter',
        model='anthropic/claude-3.5-sonnet'
    )

    # Create NER task
    ner_task = NERTask(provider)

    # Sample EMR text
    text = """
    Patient John Doe was prescribed Metformin 500mg twice daily for Type 2 Diabetes.
    He reported experiencing headaches and nausea since starting the medication on 2024-01-15.
    """

    # Extract entities
    result = ner_task.extract_entities(text)

    print(f"Text: {result.text}\n")
    print("Extracted Entities:")
    for entity in result.entities:
        print(f"  - {entity.text} ({entity.label}) at position {entity.start}-{entity.end}")


# Example 2: Information Extraction with custom schema
def example_ie():
    """Example of using IE task with custom schema"""
    print("\n=== IE Example ===\n")

    # Define custom schema for extraction
    class PatientRecord(BaseModel):
        patient_name: str = Field(description="Patient's full name")
        medications: List[Medication] = Field(description="List of medications")
        conditions: List[MedicalCondition] = Field(description="List of medical conditions")

    # Create provider
    provider = ProviderFactory.create(
        provider_name='openrouter',
        model='anthropic/claude-3.5-sonnet'
    )

    # Create IE task
    ie_task = IETask(provider)

    # Sample EMR text
    text = """
    Patient: Jane Smith
    Chief Complaint: Hypertension and Type 2 Diabetes

    Current Medications:
    - Lisinopril 10mg once daily for blood pressure
    - Metformin 1000mg twice daily for diabetes

    Medical History:
    - Hypertension diagnosed 2020, currently controlled
    - Type 2 Diabetes diagnosed 2022, active management
    """

    # Extract structured information
    result = ie_task.extract_information(
        text=text,
        schema=PatientRecord
    )

    print(f"Patient: {result.patient_name}\n")
    print("Medications:")
    for med in result.medications:
        print(f"  - {med.medication_name}: {med.dosage}, {med.frequency}")
    print("\nConditions:")
    for cond in result.conditions:
        print(f"  - {cond.condition_name} (Status: {cond.status})")


# Example 3: Using different providers
def example_providers():
    """Example of using different LLM providers"""
    print("\n=== Provider Examples ===\n")

    # OpenRouter
    print("1. OpenRouter Provider:")
    openrouter = ProviderFactory.create('openrouter')
    print(f"   Provider: {openrouter.__class__.__name__}")

    # vLLM
    print("2. vLLM Provider:")
    vllm = ProviderFactory.create('vllm', model='llama-2-7b')
    print(f"   Provider: {vllm.__class__.__name__}")

    # Ollama
    print("3. Ollama Provider:")
    ollama = ProviderFactory.create('ollama', model='llama2')
    print(f"   Provider: {ollama.__class__.__name__}")


if __name__ == "__main__":
    # Note: Make sure to set up your .env file with API keys before running

    print("EMR LLM Labelling - Example Usage\n")
    print("=" * 50)

    # Uncomment the examples you want to run:
    # example_ner()
    # example_ie()
    example_providers()

    print("\n" + "=" * 50)
    print("\nNote: Uncomment the example functions to run NER and IE examples.")
    print("Make sure your .env file is configured with the appropriate API keys.")
