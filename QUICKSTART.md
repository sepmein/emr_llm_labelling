# Quick Start Guide

Get started with EMR LLM Labelling in 5 minutes!

## Prerequisites

- Python 3.9+
- [uv](https://github.com/astral-sh/uv) (recommended) or pip
- EMR API server running (from `e:/emr_llm`)
- LLM provider API key (OpenRouter, or local Ollama/vLLM)

## Step 1: Install Dependencies

### Using uv (Recommended - Fast!)

```bash
cd e:/emr_llm_labelling

# Install uv if you haven't already
# Windows: powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
# macOS/Linux: curl -LsSf https://astral.sh/uv/install.sh | sh

# Create venv and install dependencies
uv venv
uv pip install -e .

# Activate venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
```

### Using pip (Alternative)

```bash
cd e:/emr_llm_labelling
pip install -r requirements.txt
```

## Step 2: Start EMR API Server

In a separate terminal:

```bash
cd e:/emr_llm
docker-compose up -d
```

Or without Docker:

```bash
cd e:/emr_llm
uvicorn emr_data_structure.api:app --host 0.0.0.0 --port 8000
```

Verify it's running: http://localhost:8000/docs

## Step 3: Configure Environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
# For OpenRouter (recommended for getting started)
OPENROUTER_API_KEY=your_key_here
DEFAULT_PROVIDER=openrouter
DEFAULT_MODEL=anthropic/claude-3.5-sonnet

# EMR API (should work as-is if running locally)
EMR_API_BASE_URL=http://localhost:8000
```

## Step 4: Run Your First Example

Create `test_labelling.py`:

```python
from src.data import create_emr_client
from src.providers import ProviderFactory
from src.tasks.ner import NERTask

# 1. Fetch patient data
print("Fetching patient data...")
emr_client = create_emr_client()
patients = emr_client.sample_patients(
    n=3,
    method='random',
    filters={'chief_complaint': '__not_null__'}
)
print(f"Fetched {len(patients)} patients\n")

# 2. Setup LLM provider
print("Initializing LLM provider...")
provider = ProviderFactory.create('openrouter')

# 3. Create NER task
ner_task = NERTask(provider)

# 4. Process patients
print("\nExtracting entities...\n")
for i, patient in enumerate(patients, 1):
    chief_complaint = patient.get('chief_complaint', '')
    if chief_complaint:
        print(f"Patient {i} (ID: {patient['id']}):")
        print(f"  Text: {chief_complaint[:100]}...")

        result = ner_task.extract_entities(chief_complaint)

        print(f"  Entities found: {len(result.entities)}")
        for entity in result.entities:
            print(f"    - {entity.text} ({entity.label})")
        print()
```

Run it:

```bash
python test_labelling.py
```

## What's Next?

### Try Information Extraction

```python
from src.tasks.ie import IETask
from pydantic import BaseModel, Field
from typing import List

class PatientInfo(BaseModel):
    conditions: List[str] = Field(description="Medical conditions")
    medications: List[str] = Field(description="Medications")
    symptoms: List[str] = Field(description="Symptoms")

ie_task = IETask(provider)
result = ie_task.extract_information(
    text=patient_text,
    schema=PatientInfo
)
print(f"Conditions: {result.conditions}")
print(f"Medications: {result.medications}")
```

### Explore More Examples

- [example.py](example.py) - Basic usage examples
- [example_workflow.py](example_workflow.py) - Complete workflows
- [EMR_API_INTEGRATION.md](EMR_API_INTEGRATION.md) - Detailed API docs

### Use Different LLM Providers

**Ollama (Local):**
```bash
# Install Ollama: https://ollama.ai
ollama pull llama2

# In .env:
DEFAULT_PROVIDER=ollama
```

**vLLM (Self-hosted):**
```bash
# Start vLLM server with your model
# In .env:
DEFAULT_PROVIDER=vllm
VLLM_BASE_URL=http://localhost:8000/v1
```

## Common Issues

### "Connection refused" when fetching data
- Make sure EMR API server is running: `curl http://localhost:8000/docs`
- Check `EMR_API_BASE_URL` in `.env`

### "API key is required"
- Set `OPENROUTER_API_KEY` in `.env`
- Or use local Ollama: `DEFAULT_PROVIDER=ollama`

### "No patients returned"
- Check EMR database has data
- Try without filters: `emr_client.sample_patients(n=5)`

## Project Structure

```
emr_llm_labelling/
├── src/
│   ├── providers/     # LLM providers (OpenRouter, vLLM, Ollama)
│   ├── tasks/         # NER and IE tasks
│   ├── models/        # Pydantic models
│   └── data/          # EMR API client
├── data/
│   ├── raw/           # Raw data
│   └── processed/     # Labelled data
├── example.py         # Basic examples
├── example_workflow.py # Complete workflows
└── README.md          # Full documentation
```

## Need Help?

- Read the [full README](README.md)
- Check [EMR API Integration guide](EMR_API_INTEGRATION.md)
- Review [example_workflow.py](example_workflow.py) for complete examples

Happy labelling! 🏥🤖
