# EMR LLM Labelling

A project for labelling Electronic Medical Records (EMR) data using Large Language Models with the [instructor](https://github.com/jxnl/instructor) framework. Supports Named Entity Recognition (NER) and Information Extraction (IE) tasks.

## Features

- **Multiple LLM Providers**: Support for OpenRouter, vLLM, and Ollama
- **Structured Outputs**: Uses instructor framework for reliable structured data extraction
- **Flexible Tasks**: Built-in support for NER and IE tasks with customizable schemas
- **Type-Safe**: Leverages Pydantic models for type safety and validation
- **EMR API Integration**: Seamlessly fetches patient data from the EMR Data Sampling API

## Project Structure

```
emr_llm_labelling/
├── src/
│   ├── providers/          # LLM provider implementations
│   │   ├── base.py        # Base provider class
│   │   ├── openrouter.py  # OpenRouter provider
│   │   ├── vllm.py        # vLLM provider
│   │   ├── ollama.py      # Ollama provider
│   │   └── factory.py     # Provider factory
│   ├── tasks/             # Task implementations
│   │   ├── ner.py         # Named Entity Recognition
│   │   └── ie.py          # Information Extraction
│   ├── models/            # Pydantic models
│   └── data/              # Data fetching and processing
├── data/
│   ├── raw/               # Raw EMR data
│   └── processed/         # Processed/labelled data
├── tests/                 # Unit tests
├── example.py             # Example usage
├── requirements.txt       # Python dependencies
└── .env.example          # Environment variables template
```

## Installation

### Using uv (Recommended)

[uv](https://github.com/astral-sh/uv) is a fast Python package installer and resolver.

**Quick Setup (Automated):**

```bash
# macOS/Linux
./setup.sh

# Windows PowerShell
.\setup.ps1
```

**Manual Setup:**

1. **Install uv** (if not already installed):
```bash
# On macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

2. **Clone and setup**:
```bash
git clone <repository-url>
cd emr_llm_labelling

# Create virtual environment and install dependencies
uv venv
uv pip install -e .
```

3. **Activate the virtual environment**:
```bash
# On macOS/Linux
source .venv/bin/activate

# On Windows
.venv\Scripts\activate
```

4. **Set up environment variables**:
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

📖 See [UV_GUIDE.md](UV_GUIDE.md) for detailed uv usage instructions.

### Using pip (Alternative)

1. Clone the repository:
```bash
git clone <repository-url>
cd emr_llm_labelling
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

## Configuration

Edit the [.env](.env) file with your configuration:

```env
# OpenRouter Configuration
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# vLLM Configuration
VLLM_BASE_URL=http://localhost:8000/v1
VLLM_API_KEY=optional_api_key

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434

# EMR Data Source API
EMR_API_BASE_URL=your_emr_api_url_here
EMR_API_KEY=your_emr_api_key_here

# Default LLM Provider
DEFAULT_PROVIDER=openrouter
DEFAULT_MODEL=anthropic/claude-3.5-sonnet
```

## Usage

### Basic Example

```python
from src.providers import ProviderFactory
from src.tasks.ner import NERTask

# Create a provider
provider = ProviderFactory.create(
    provider_name='openrouter',
    model='anthropic/claude-3.5-sonnet'
)

# Create NER task
ner_task = NERTask(provider)

# Extract entities
text = "Patient John Doe was prescribed Metformin 500mg for Type 2 Diabetes."
result = ner_task.extract_entities(text)

for entity in result.entities:
    print(f"{entity.text} ({entity.label})")
```

### Information Extraction with Custom Schema

```python
from src.providers import ProviderFactory
from src.tasks.ie import IETask
from pydantic import BaseModel, Field
from typing import List

# Define your extraction schema
class PatientInfo(BaseModel):
    name: str = Field(description="Patient name")
    age: int = Field(description="Patient age")
    medications: List[str] = Field(description="List of medications")

# Create provider and task
provider = ProviderFactory.create('openrouter')
ie_task = IETask(provider)

# Extract structured information
text = "Patient Jane Smith, 45 years old, is taking Lisinopril and Metformin."
result = ie_task.extract_information(
    text=text,
    schema=PatientInfo
)

print(f"Name: {result.name}, Age: {result.age}")
print(f"Medications: {', '.join(result.medications)}")
```

### Using Different Providers

```python
from src.providers import ProviderFactory

# OpenRouter
openrouter = ProviderFactory.create('openrouter', model='anthropic/claude-3.5-sonnet')

# vLLM (self-hosted)
vllm = ProviderFactory.create('vllm', model='llama-2-7b')

# Ollama (local)
ollama = ProviderFactory.create('ollama', model='llama2')
```

## LLM Providers

### OpenRouter
- Access to various commercial and open-source models
- Requires API key from [OpenRouter](https://openrouter.ai/)
- Best for production use with high-quality models

### vLLM
- Self-hosted models using vLLM server
- OpenAI-compatible API
- Best for high-throughput inference with your own models

### Ollama
- Local models running on your machine
- Easy setup with Ollama
- Best for development and privacy-sensitive applications

## Tasks

### Named Entity Recognition (NER)

Extract named entities from medical text:
- PERSON (patient names, doctor names)
- MEDICATION (drug names)
- CONDITION (diseases, diagnoses)
- PROCEDURE (medical procedures)
- DATE (dates and times)
- DOSAGE (medication dosages)
- SYMPTOM (symptoms)

### Information Extraction (IE)

Extract structured information according to custom Pydantic schemas. Define your own models for:
- Patient demographics
- Medical history
- Treatment plans
- Lab results
- Clinical notes

## EMR Data Integration

This project integrates with the **EMR LLM Data Sampling API** (located at `e:/emr_llm`) to fetch patient records.

### Quick Start

1. **Start the EMR API server:**
   ```bash
   cd e:/emr_llm
   docker-compose up -d
   # OR
   uvicorn emr_data_structure.api:app --host 0.0.0.0 --port 8000
   ```

2. **Configure the connection** in [.env](.env):
   ```env
   EMR_API_BASE_URL=http://localhost:8000
   ```

3. **Fetch and label data:**
   ```python
   from src.data import create_emr_client
   from src.providers import ProviderFactory
   from src.tasks.ner import NERTask

   # Fetch patient data
   emr_client = create_emr_client()
   patients = emr_client.sample_patients(n=10, method='random')

   # Setup LLM and perform NER
   provider = ProviderFactory.create('openrouter')
   ner_task = NERTask(provider)

   for patient in patients:
       text = patient.get('chief_complaint', '')
       if text:
           result = ner_task.extract_entities(text)
           print(f"Extracted {len(result.entities)} entities")
   ```

For detailed EMR API integration documentation, see [EMR_API_INTEGRATION.md](EMR_API_INTEGRATION.md).

## Development

### Using uv

This project supports [uv](https://github.com/astral-sh/uv) for fast dependency management. See [UV_GUIDE.md](UV_GUIDE.md) for detailed instructions.

Quick commands:
```bash
uv venv                    # Create virtual environment
uv pip install -e .        # Install project
uv pip install -e ".[dev]" # Install with dev dependencies
```

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black src/
```

## Examples

- [example.py](example.py) - Basic provider and task usage examples
- [example_workflow.py](example_workflow.py) - Complete workflow with EMR API integration

## Dependencies

- **instructor**: Structured outputs from LLMs
- **pydantic**: Data validation and settings management
- **openai**: OpenAI-compatible API client (for OpenRouter and vLLM)
- **ollama**: Ollama Python client
- **python-dotenv**: Environment variable management

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]

## Acknowledgments

- [instructor](https://github.com/jxnl/instructor) - Structured outputs from LLMs
- [OpenRouter](https://openrouter.ai/) - LLM API aggregator
- [vLLM](https://github.com/vllm-project/vllm) - High-throughput LLM serving
- [Ollama](https://ollama.ai/) - Local LLM runtime
