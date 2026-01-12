# Instructor Integration Guide

This document explains how the instructor library is integrated into the EMR LLM Labelling project and best practices for using it.

## What is Instructor?

Instructor is a Python library that enables reliable structured outputs from Large Language Models. It uses Pydantic models to define schemas and automatically validates LLM responses, with built-in retry logic for validation failures.

**Key Benefits:**
- ✅ Type-safe structured outputs
- ✅ Automatic validation with Pydantic
- ✅ Retry logic on validation failures
- ✅ Support for multiple LLM providers
- ✅ Field-level descriptions guide the LLM

## Current Integration

### Provider Layer

All LLM providers in this project are wrapped with instructor:

**OpenRouter/vLLM (OpenAI-compatible):**
```python
from openai import OpenAI
import instructor

client = OpenAI(api_key=key, base_url=url)
instructor_client = instructor.from_openai(client)
```

**Ollama:**
```python
from ollama import Client
import instructor

client = Client(host=url)
instructor_client = instructor.from_ollama(client, mode=instructor.Mode.JSON)
```

### Structured Completion

The `BaseLLMProvider.structured_complete()` method uses instructor:

```python
def structured_complete(
    self,
    messages: list[dict],
    response_model: Type[BaseModel],
    **kwargs
) -> BaseModel:
    return self.instructor_client.chat.completions.create(
        model=self.model,
        messages=messages,
        response_model=response_model,
        **kwargs
    )
```

## Using Instructor in Tasks

### Named Entity Recognition (NER)

The NER task uses a predefined `NERResult` Pydantic model:

```python
from src.tasks.ner import NERTask
from src.providers import ProviderFactory

provider = ProviderFactory.create('openrouter')
ner_task = NERTask(provider, entity_types=['MEDICATION', 'CONDITION', 'DOSAGE'])

result = ner_task.extract_entities("Patient prescribed Metformin 500mg for diabetes.")
# result is a validated NERResult instance
for entity in result.entities:
    print(f"{entity.text} ({entity.label})")
```

### Information Extraction (IE)

The IE task accepts custom Pydantic schemas:

```python
from pydantic import BaseModel, Field
from typing import List
from src.tasks.ie import IETask

class MedicalRecord(BaseModel):
    """Custom schema for extraction"""
    patient_name: str = Field(description="Full name of the patient")
    age: int = Field(description="Patient age in years")
    conditions: List[str] = Field(description="List of diagnosed medical conditions")
    medications: List[str] = Field(description="List of prescribed medications")

ie_task = IETask(provider)
result = ie_task.extract_information(
    text="John Doe, 45, has hypertension and takes Lisinopril daily.",
    schema=MedicalRecord
)
# result is a validated MedicalRecord instance
print(result.patient_name)  # "John Doe"
print(result.age)  # 45
```

## Best Practices

### 1. Write Descriptive Field Descriptions

Field descriptions guide the LLM on what to extract:

```python
class PatientInfo(BaseModel):
    # ❌ Bad: No description
    name: str

    # ✅ Good: Clear description
    name: str = Field(description="Patient's full legal name as it appears in records")

    # ✅ Better: Include format expectations
    birth_date: str = Field(description="Patient's date of birth in YYYY-MM-DD format")
```

### 2. Use Optional Fields for Uncertain Data

```python
from typing import Optional

class Medication(BaseModel):
    name: str = Field(description="Medication name")
    dosage: Optional[str] = Field(default=None, description="Dosage if specified")
    frequency: Optional[str] = Field(default=None, description="How often taken")
```

### 3. Use Lists for Multiple Items

```python
class ClinicalNote(BaseModel):
    symptoms: List[str] = Field(
        default_factory=list,
        description="List of all symptoms mentioned"
    )
    diagnoses: List[str] = Field(
        default_factory=list,
        description="List of all diagnoses"
    )
```

### 4. Nested Models for Complex Structures

```python
class Medication(BaseModel):
    name: str = Field(description="Medication name")
    dosage: str = Field(description="Dosage amount")

class PatientRecord(BaseModel):
    patient_id: str = Field(description="Unique patient identifier")
    medications: List[Medication] = Field(
        default_factory=list,
        description="List of prescribed medications with details"
    )
```

### 5. Use Enums for Constrained Values

```python
from enum import Enum

class Severity(str, Enum):
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"

class Condition(BaseModel):
    name: str = Field(description="Condition name")
    severity: Severity = Field(description="Severity level")
```

### 6. Add Validation with Pydantic Validators

```python
from pydantic import BaseModel, Field, field_validator

class PatientAge(BaseModel):
    age: int = Field(description="Patient age in years")

    @field_validator('age')
    @classmethod
    def validate_age(cls, v):
        if v < 0 or v > 150:
            raise ValueError('Age must be between 0 and 150')
        return v
```

## Advanced Features

### Retry Logic

Instructor automatically retries on validation failures. You can configure this:

```python
result = provider.structured_complete(
    messages=messages,
    response_model=MyModel,
    max_retries=3  # Default is 3
)
```

### Partial Responses

For streaming or partial data:

```python
from instructor import Partial

result = provider.structured_complete(
    messages=messages,
    response_model=Partial[MyModel],
    stream=True
)
```

### Multiple Extraction Modes

Instructor supports different modes for different providers:

- `instructor.Mode.TOOLS` - Function calling (OpenAI, Anthropic)
- `instructor.Mode.JSON` - JSON mode (Ollama, some open models)
- `instructor.Mode.MD_JSON` - Markdown JSON (fallback)

The project automatically selects the appropriate mode per provider.

## Common Patterns

### Pattern 1: Extract with Confidence Scores

```python
class EntityWithConfidence(BaseModel):
    text: str = Field(description="Entity text")
    label: str = Field(description="Entity type")
    confidence: float = Field(
        description="Confidence score between 0 and 1",
        ge=0.0,
        le=1.0
    )
```

### Pattern 2: Extract with Reasoning

```python
class DiagnosisWithReasoning(BaseModel):
    diagnosis: str = Field(description="The diagnosis")
    reasoning: str = Field(description="Clinical reasoning for this diagnosis")
    supporting_evidence: List[str] = Field(
        description="Evidence from the text supporting this diagnosis"
    )
```

### Pattern 3: Hierarchical Extraction

```python
class LabTest(BaseModel):
    test_name: str
    result: str
    unit: Optional[str] = None

class LabReport(BaseModel):
    report_date: str
    tests: List[LabTest]

class PatientVisit(BaseModel):
    visit_date: str
    chief_complaint: str
    lab_reports: List[LabReport]
```

## Troubleshooting

### Issue: Validation Errors

If you get validation errors, check:
1. Field types match expected data
2. Required fields are not Optional when they should be
3. Field descriptions are clear and unambiguous

### Issue: Empty or Missing Data

If fields are consistently empty:
1. Improve field descriptions
2. Add examples in the system prompt
3. Make fields Optional if data may not be present

### Issue: Incorrect Extractions

If extractions are wrong:
1. Add more specific field descriptions
2. Use enums for constrained values
3. Add validation logic with Pydantic validators
4. Improve system prompt instructions

## Examples in This Project

See these files for working examples:

- [src/tasks/ner.py](src/tasks/ner.py) - NER with predefined schema
- [src/tasks/ie.py](src/tasks/ie.py) - IE with custom schemas
- [src/models/__init__.py](src/models/__init__.py) - Example Pydantic models
- [example_workflow.py](example_workflow.py) - Complete workflows

## Resources

- Instructor GitHub: https://github.com/jxnl/instructor
- Instructor Documentation: https://python.useinstructor.com/
- Pydantic Documentation: https://docs.pydantic.dev/

## Adding New Extraction Tasks

To create a new extraction task:

1. **Define your Pydantic model:**
```python
# In src/models/__init__.py or a new file
class MyCustomExtraction(BaseModel):
    field1: str = Field(description="Clear description")
    field2: List[str] = Field(description="Another field")
```

2. **Create a task class:**
```python
# In src/tasks/my_task.py
from ..providers import BaseLLMProvider
from ..models import MyCustomExtraction

class MyTask:
    def __init__(self, provider: BaseLLMProvider):
        self.provider = provider

    def extract(self, text: str) -> MyCustomExtraction:
        messages = [
            {"role": "system", "content": "Your instructions"},
            {"role": "user", "content": f"Extract from: {text}"}
        ]
        return self.provider.structured_complete(
            messages=messages,
            response_model=MyCustomExtraction
        )
```

3. **Use it:**
```python
from src.providers import ProviderFactory
from src.tasks.my_task import MyTask

provider = ProviderFactory.create('openrouter')
task = MyTask(provider)
result = task.extract("Your text here")
```

That's it! Instructor handles all the validation and retry logic automatically.
