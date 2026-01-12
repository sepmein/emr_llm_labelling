# EMR API Integration Guide

This document explains how to integrate the EMR LLM Labelling project with the EMR Data Sampling API.

## Overview

The EMR LLM Labelling project fetches patient data from the **EMR LLM Data Sampling API** (located at `e:/emr_llm`), which provides a FastAPI-based REST API for sampling patient records from Electronic Medical Record databases.

## Prerequisites

1. **EMR API Server** must be running
2. **Database** configured in the EMR API project
3. **API credentials** (if authentication is enabled)

## Starting the EMR API Server

### Option 1: Using Docker (Recommended)

```bash
cd e:/emr_llm
docker-compose up -d
```

The API will be available at `http://localhost:8000`

### Option 2: Using Python Directly

```bash
cd e:/emr_llm
pip install -r requirements.txt
uvicorn emr_data_structure.api:app --host 0.0.0.0 --port 8000
```

### Verify the API is Running

Visit `http://localhost:8000/docs` to see the interactive API documentation.

## Configuration

Edit your [.env](.env) file:

```env
# EMR Data Source API
EMR_API_BASE_URL=http://localhost:8000
EMR_API_KEY=  # Optional, leave empty if no authentication
```

## Using the EMR Client

### Basic Usage

```python
from src.data import create_emr_client

# Create client
emr_client = create_emr_client()

# Fetch 10 random patients
patients = emr_client.sample_patients(n=10, method='random')

# Print patient IDs
for patient in patients:
    print(f"Patient ID: {patient['id']}")
```

### Sampling Methods

The EMR API supports four sampling methods:

#### 1. Random Sampling (Default)
```python
patients = emr_client.sample_patients(n=10, method='random')
```

#### 2. First-N Sampling
```python
# Get first 5 patients (ordered by ID)
patients = emr_client.sample_patients(n=5, method='first-n')
```

#### 3. Last-N Sampling
```python
# Get last 5 patients (ordered by ID descending)
patients = emr_client.sample_patients(n=5, method='last-n')
```

#### 4. Systematic Sampling
```python
# Get every 3rd patient
patients = emr_client.sample_patients(n=20, method='systematic', step=3)
```

### Filtering Patients

Use filters to get specific patient cohorts:

#### Equality Filters
```python
# Get patients from organization '001'
patients = emr_client.sample_patients(
    n=10,
    filters={'org_code': '001'}
)
```

#### Null Checks
```python
# Get patients with chief complaints (not null)
patients = emr_client.sample_patients(
    n=10,
    filters={'chief_complaint': '__not_null__'}
)

# Get patients still in hospital (discharge_date is null)
patients = emr_client.sample_patients(
    n=5,
    filters={'discharge_date': '__null__'}
)
```

#### Combined Filters
```python
# Multiple conditions (AND logic)
patients = emr_client.sample_patients(
    n=10,
    filters={
        'org_code': '001',
        'chief_complaint': '__not_null__'
    }
)
```

## Patient Data Structure

Each patient record contains:

### Primary Fields
- `id` - Patient ID
- `name` - Patient name
- `gender` - Gender
- `birth_date` - Date of birth
- `org_code` - Organization code
- `chief_complaint` - Chief complaint text
- `present_illness` - Present illness description
- `past_history` - Past medical history
- `diagnosis` - Diagnosis information

### Nested Medical Records (Arrays)
- `emr_activity_info` - Patient activities/visits
- `emr_admission_info` - Admission information
- `emr_admission_record` - Admission records
- `emr_daily_course` - Daily clinical course
- `emr_death_info` - Death information
- `emr_discharge_info` - Discharge information
- `emr_ex_clinical` - Clinical examinations
  - `ex_clinical_items` - Nested clinical exam items
- `emr_ex_lab` - Laboratory examinations
  - `ex_lab_items` - Nested lab test items
- `emr_first_course` - First course of treatment
- `emr_order` - Medical orders
  - `order_items` - Nested order items
- `emr_outpatient_obs` - Outpatient observations
- `emr_outpatient_record` - Outpatient records
- `emr_vital_signs_record` - Vital signs

## Extracting Text for Labelling

### Extract Specific Fields

```python
# Extract specific text fields
patient_texts = emr_client.get_patient_texts(
    patients,
    text_fields=[
        'chief_complaint',
        'present_illness',
        'diagnosis'
    ]
)

for pt in patient_texts:
    print(f"Patient {pt['patient_id']}:")
    for field, text in pt['texts'].items():
        print(f"  {field}: {text}")
```

### Extract All Text Content

```python
# Get all text from a patient record
for patient in patients:
    full_text = emr_client.get_all_text_content(patient)
    print(f"Patient {patient['id']}: {len(full_text)} characters")
```

## Complete Workflow Example

```python
from src.data import create_emr_client
from src.providers import ProviderFactory
from src.tasks.ner import NERTask

# 1. Fetch EMR data
emr_client = create_emr_client()
patients = emr_client.sample_patients(
    n=5,
    method='random',
    filters={'chief_complaint': '__not_null__'}
)

# 2. Setup LLM provider
provider = ProviderFactory.create('openrouter')

# 3. Create NER task
ner_task = NERTask(provider)

# 4. Process each patient
for patient in patients:
    chief_complaint = patient.get('chief_complaint', '')
    if chief_complaint:
        # Extract entities
        result = ner_task.extract_entities(chief_complaint)

        print(f"Patient {patient['id']}:")
        for entity in result.entities:
            print(f"  - {entity.text} ({entity.label})")
```

## API Endpoints Reference

### GET /sample

Fetch sampled patient records.

**Query Parameters:**
- `n` (int, 1-1000): Sample size (default: 5)
- `method` (string): Sampling method - `random`, `first-n`, `last-n`, `systematic` (default: random)
- `step` (int): Step size for systematic sampling
- `schema` (string): Database schema name (default: emr_back)
- `filters` (JSON string): Filters on patient table

**Example:**
```bash
curl "http://localhost:8000/sample?n=10&method=random&filters={\"org_code\":\"001\"}"
```

## Troubleshooting

### Connection Refused
- Ensure the EMR API server is running
- Check `EMR_API_BASE_URL` in your `.env` file
- Verify the port (default: 8000)

### No Data Returned
- Check database connection in `e:/emr_llm/emr_data_structure/config.yaml`
- Verify database has patient data
- Try without filters first

### Authentication Errors
- Set `EMR_API_KEY` in `.env` if the API requires authentication
- Contact your API administrator for credentials

## Advanced Usage

### Custom Client Configuration

```python
from src.data import EMRDataClient

# Custom base URL and API key
client = EMRDataClient(
    base_url='http://custom-server:8000',
    api_key='your-api-key'
)
```

### Accessing Nested Data

```python
# Access nested fields using dot notation
for patient in patients:
    # Get first lab exam's first item
    value = emr_client._get_nested_field(
        patient,
        'emr_ex_lab.0.ex_lab_items.0.test_name'
    )
    print(f"First lab test: {value}")
```

## See Also

- [EMR API Documentation](e:/emr_llm/README.md)
- [Example Workflow](example_workflow.py)
- [Main README](README.md)
