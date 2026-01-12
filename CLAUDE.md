# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

EMR LLM Labelling is a system for labelling Electronic Medical Records (EMR) data using Large Language Models with the instructor framework. It provides Named Entity Recognition (NER) and Information Extraction (IE) capabilities with structured, validated outputs via Pydantic models.

## Setup and Development Commands

### Environment Setup

**Using uv (recommended - 10-100x faster than pip):**
```bash
# Automated setup
./setup.sh              # macOS/Linux
.\setup.ps1             # Windows

# Manual setup
uv venv
uv pip install -e .
uv pip install -e ".[dev]"  # Include dev dependencies
```

**Using pip (alternative):**
```bash
pip install -r requirements.txt
```

### Running Tests

```bash
pytest tests/                    # Run all tests
pytest tests/test_providers.py   # Run specific test file
pytest -v                        # Verbose output
pytest -k "test_name"            # Run specific test by name
```

### Code Formatting and Linting

```bash
black src/                       # Format code (line-length: 100)
ruff check src/                  # Lint code
ruff check --fix src/            # Auto-fix linting issues
```

### EMR API Server (Required for Data Fetching)

The project depends on a separate EMR API server located at `e:/emr_llm`:

```bash
# Start EMR API server
cd e:/emr_llm
docker-compose up -d

# Or without Docker
cd e:/emr_llm
uvicorn emr_data_structure.api:app --host 0.0.0.0 --port 8000

# Verify it's running
curl http://localhost:8000/docs
```

## Architecture

### Core Design Pattern: Provider-Task-Model

The system uses a three-layer architecture:

1. **Providers Layer** (`src/providers/`): Abstracts LLM access
2. **Tasks Layer** (`src/tasks/`): Implements NER/IE logic
3. **Models Layer** (`src/models/`): Defines Pydantic schemas for structured outputs

### Provider System

All LLM providers inherit from `BaseLLMProvider` and are instantiated via `ProviderFactory`:

```python
# Factory pattern - providers are registered in factory._providers dict
provider = ProviderFactory.create('openrouter')  # or 'vllm', 'ollama'
```

**Key architectural points:**
- Each provider wraps its client with `instructor.from_*()` to enable structured outputs
- Providers support both `complete()` (raw text) and `structured_complete()` (Pydantic models)
- Provider selection defaults to `DEFAULT_PROVIDER` env var if not specified
- All providers use OpenAI-compatible interfaces (OpenRouter, vLLM) or instructor's Ollama integration

**Adding a new provider:**
1. Create class inheriting `BaseLLMProvider` in `src/providers/`
2. Implement `_initialize()` and `complete()` methods
3. Wrap client with appropriate `instructor.from_*()` method
4. Register in `ProviderFactory._providers` dict
5. Export from `src/providers/__init__.py`

### Task System

Tasks consume providers and return structured Pydantic models:

**NER Task** (`src/tasks/ner.py`):
- Extracts entities with configurable entity types
- Returns `NERResult` with list of `Entity` objects
- Supports batch processing via `batch_extract()`

**IE Task** (`src/tasks/ie.py`):
- Accepts custom Pydantic schemas for extraction
- Three extraction modes:
  - `extract_information()`: Basic extraction
  - `batch_extract()`: Process multiple texts
  - `extract_with_context()`: Include additional context in prompt
- Returns instances of the provided schema

**Adding a new task:**
1. Create class in `src/tasks/` that accepts a `BaseLLMProvider`
2. Use `provider.structured_complete()` with a Pydantic response model
3. Construct appropriate system/user messages for the LLM
4. Export from `src/tasks/__init__.py`

### EMR Data Integration

The `EMRDataClient` (`src/data/emr_client.py`) fetches patient records from the separate EMR API:

**Key methods:**
- `sample_patients()`: Fetch patients with sampling methods (random, first-n, last-n, systematic)
- `get_patient_texts()`: Extract specific text fields from patient records
- `get_all_text_content()`: Recursively extract all text from nested patient data

**Filtering:**
- Supports equality filters: `{"org_code": "001"}`
- Supports null checks: `{"chief_complaint": "__not_null__"}` or `{"discharge_date": "__null__"}`
- Multiple filters use AND logic

**Patient data structure:**
- Primary fields: id, name, gender, birth_date, chief_complaint, diagnosis, etc.
- Nested arrays: emr_admission_info, emr_ex_lab, emr_order, emr_vital_signs_record, etc.
- Item tables nested within parents: ex_lab_items under emr_ex_lab, order_items under emr_order

## Configuration

### Environment Variables (.env)

**Required for LLM providers:**
- `OPENROUTER_API_KEY`: For OpenRouter provider
- `DEFAULT_PROVIDER`: Which provider to use ('openrouter', 'vllm', 'ollama')
- `DEFAULT_MODEL`: Default model name (e.g., 'anthropic/claude-3.5-sonnet')

**Required for EMR data:**
- `EMR_API_BASE_URL`: EMR API endpoint (default: http://localhost:8000)
- `EMR_API_KEY`: Optional API key for EMR API

**Optional provider configs:**
- `VLLM_BASE_URL`, `VLLM_API_KEY`: For vLLM provider
- `OLLAMA_BASE_URL`: For Ollama provider

### Provider Configuration

Providers read from environment variables but can be overridden:

```python
# Uses env vars
provider = ProviderFactory.create('openrouter')

# Override with kwargs
provider = ProviderFactory.create(
    'openrouter',
    api_key='custom-key',
    base_url='https://custom-url.com'
)
```

## Common Workflows

### Complete Labelling Workflow

```python
from src.data import create_emr_client
from src.providers import ProviderFactory
from src.tasks.ner import NERTask

# 1. Fetch data
emr_client = create_emr_client()
patients = emr_client.sample_patients(
    n=10,
    method='random',
    filters={'chief_complaint': '__not_null__'}
)

# 2. Setup provider and task
provider = ProviderFactory.create('openrouter')
ner_task = NERTask(provider)

# 3. Process
for patient in patients:
    text = patient.get('chief_complaint', '')
    result = ner_task.extract_entities(text)
    # result.entities contains Entity objects with text, label, start, end
```

### Custom IE Schema

```python
from pydantic import BaseModel, Field
from src.tasks.ie import IETask

class CustomSchema(BaseModel):
    field1: str = Field(description="Description for LLM")
    field2: List[str] = Field(description="Another field")

ie_task = IETask(provider)
result = ie_task.extract_information(text, schema=CustomSchema)
# result is a CustomSchema instance with validated data
```

## Important Implementation Details

### Instructor Integration

All providers use the instructor library to guarantee structured outputs:
- OpenRouter/vLLM: `instructor.from_openai(client)`
- Ollama: `instructor.from_ollama(client, mode=instructor.Mode.JSON)`

This ensures LLM responses conform to Pydantic schemas with automatic retries on validation failures.

### Pydantic Models

All structured outputs use Pydantic v2:
- Field descriptions guide LLM extraction
- Automatic validation ensures type safety
- Use `model_dump()` to convert to dict (not `dict()` from Pydantic v1)

### EMR API Dependency

The EMR API server must be running for data fetching to work. It's a separate FastAPI service that:
- Connects to a PostgreSQL database with EMR data
- Provides `/sample` endpoint for patient sampling
- Returns hierarchically structured JSON with nested medical records

## Testing Considerations

When writing tests:
- Mock external API calls (OpenRouter, EMR API) to avoid dependencies
- Use `pytest.raises()` for error cases (e.g., invalid provider names)
- Provider initialization without API keys should raise `ValueError`
- Test both `complete()` and `structured_complete()` methods for providers

## File Organization

- `src/providers/`: LLM provider implementations (base, factory, openrouter, vllm, ollama)
- `src/tasks/`: Task implementations (ner.py, ie.py)
- `src/models/`: Pydantic models for outputs (Entity, NERResult, IEResult, etc.)
- `src/data/`: EMR API client (emr_client.py)
- `example.py`: Basic provider/task usage examples
- `example_workflow.py`: Complete end-to-end workflows with EMR integration
- `tests/`: Unit tests

## Documentation References

- `README.md`: Complete project documentation
- `QUICKSTART.md`: 5-minute getting started guide
- `UV_GUIDE.md`: Detailed uv package manager usage
- `EMR_API_INTEGRATION.md`: EMR API integration details and examples
