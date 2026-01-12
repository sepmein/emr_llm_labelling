"""
Complete workflow example: Fetch EMR data and perform NER/IE labelling
"""

from src.data import create_emr_client
from src.providers import ProviderFactory
from src.tasks.ner import NERTask
from src.tasks.ie import IETask
from pydantic import BaseModel, Field
from typing import List, Optional
import json


# Define custom schemas for medical information extraction
class MedicalConditionExtraction(BaseModel):
    """Extracted medical condition with details"""
    condition_name: str = Field(description="Name of the medical condition or diagnosis")
    severity: Optional[str] = Field(default=None, description="Severity level (mild, moderate, severe)")
    status: Optional[str] = Field(default=None, description="Current status (active, resolved, chronic)")
    onset_date: Optional[str] = Field(default=None, description="When the condition started")


class MedicationExtraction(BaseModel):
    """Extracted medication information"""
    medication_name: str = Field(description="Name of the medication")
    dosage: Optional[str] = Field(default=None, description="Dosage amount and unit")
    frequency: Optional[str] = Field(default=None, description="How often taken (e.g., twice daily)")
    route: Optional[str] = Field(default=None, description="Route of administration (oral, IV, etc.)")
    indication: Optional[str] = Field(default=None, description="What condition it's treating")


class PatientClinicalSummary(BaseModel):
    """Complete clinical summary extracted from patient record"""
    chief_complaint: Optional[str] = Field(default=None, description="Main reason for visit")
    conditions: List[MedicalConditionExtraction] = Field(default_factory=list, description="Medical conditions")
    medications: List[MedicationExtraction] = Field(default_factory=list, description="Current medications")
    symptoms: List[str] = Field(default_factory=list, description="Reported symptoms")
    vital_signs_summary: Optional[str] = Field(default=None, description="Summary of vital signs if present")


def example_1_fetch_and_ner():
    """Example 1: Fetch EMR data and perform Named Entity Recognition"""
    print("=" * 80)
    print("Example 1: Fetch EMR Data and Perform NER")
    print("=" * 80)

    # Step 1: Create EMR client and fetch patient data
    print("\n[1] Fetching patient data from EMR API...")
    emr_client = create_emr_client()

    # Fetch 3 random patients with chief complaints
    patients = emr_client.sample_patients(
        n=3,
        method='random',
        filters={'chief_complaint': '__not_null__'}
    )
    print(f"   Fetched {len(patients)} patients")

    # Step 2: Create LLM provider
    print("\n[2] Initializing LLM provider...")
    provider = ProviderFactory.create(
        provider_name='openrouter',
        model='anthropic/claude-3.5-sonnet'
    )

    # Step 3: Create NER task
    print("\n[3] Setting up NER task...")
    ner_task = NERTask(
        provider=provider,
        entity_types=['PERSON', 'MEDICATION', 'CONDITION', 'SYMPTOM', 'DATE', 'DOSAGE']
    )

    # Step 4: Process each patient
    print("\n[4] Processing patients with NER...")
    for i, patient in enumerate(patients, 1):
        print(f"\n   --- Patient {i} (ID: {patient.get('id')}) ---")

        # Extract chief complaint text
        chief_complaint = patient.get('chief_complaint', '')
        if chief_complaint:
            print(f"   Chief Complaint: {chief_complaint[:100]}...")

            # Perform NER
            ner_result = ner_task.extract_entities(chief_complaint)

            print(f"   Extracted {len(ner_result.entities)} entities:")
            for entity in ner_result.entities:
                print(f"      - {entity.text} ({entity.label})")


def example_2_fetch_and_ie():
    """Example 2: Fetch EMR data and perform Information Extraction"""
    print("\n" + "=" * 80)
    print("Example 2: Fetch EMR Data and Perform Information Extraction")
    print("=" * 80)

    # Step 1: Fetch patient data
    print("\n[1] Fetching patient data...")
    emr_client = create_emr_client()

    patients = emr_client.sample_patients(
        n=2,
        method='random',
        filters={'chief_complaint': '__not_null__'}
    )
    print(f"   Fetched {len(patients)} patients")

    # Step 2: Create provider and IE task
    print("\n[2] Initializing LLM provider and IE task...")
    provider = ProviderFactory.create('openrouter')
    ie_task = IETask(provider)

    # Step 3: Process each patient
    print("\n[3] Extracting structured information...")
    for i, patient in enumerate(patients, 1):
        print(f"\n   --- Patient {i} (ID: {patient.get('id')}) ---")

        # Get all text content from patient record
        full_text = emr_client.get_all_text_content(patient)

        if full_text:
            print(f"   Processing {len(full_text)} characters of text...")

            # Extract structured clinical summary
            summary = ie_task.extract_information(
                text=full_text,
                schema=PatientClinicalSummary,
                instructions="Extract comprehensive clinical information from this patient record."
            )

            print(f"\n   Clinical Summary:")
            print(f"      Chief Complaint: {summary.chief_complaint}")
            print(f"      Conditions: {len(summary.conditions)}")
            for cond in summary.conditions:
                print(f"         - {cond.condition_name} ({cond.status})")
            print(f"      Medications: {len(summary.medications)}")
            for med in summary.medications:
                print(f"         - {med.medication_name}: {med.dosage} {med.frequency}")
            print(f"      Symptoms: {', '.join(summary.symptoms)}")


def example_3_batch_processing():
    """Example 3: Batch process multiple patients"""
    print("\n" + "=" * 80)
    print("Example 3: Batch Processing Multiple Patients")
    print("=" * 80)

    # Fetch patients
    print("\n[1] Fetching patient data...")
    emr_client = create_emr_client()
    patients = emr_client.sample_patients(n=5, method='random')
    print(f"   Fetched {len(patients)} patients")

    # Extract text fields
    print("\n[2] Extracting text fields...")
    patient_texts = emr_client.get_patient_texts(
        patients,
        text_fields=['chief_complaint', 'present_illness', 'diagnosis']
    )

    # Setup NER task
    print("\n[3] Setting up batch NER processing...")
    provider = ProviderFactory.create('openrouter')
    ner_task = NERTask(provider)

    # Collect all texts for batch processing
    texts_to_process = []
    for pt in patient_texts:
        for field, text in pt['texts'].items():
            if text:
                texts_to_process.append(text)

    print(f"   Processing {len(texts_to_process)} text segments...")

    # Batch process
    results = ner_task.batch_extract(texts_to_process)

    print(f"\n[4] Results:")
    total_entities = sum(len(r.entities) for r in results)
    print(f"   Total entities extracted: {total_entities}")


def example_4_save_labelled_data():
    """Example 4: Fetch, label, and save results"""
    print("\n" + "=" * 80)
    print("Example 4: Fetch, Label, and Save Results")
    print("=" * 80)

    # Fetch and process
    print("\n[1] Fetching and processing data...")
    emr_client = create_emr_client()
    patients = emr_client.sample_patients(n=2, method='random')

    provider = ProviderFactory.create('openrouter')
    ie_task = IETask(provider)

    # Process and collect results
    labelled_data = []
    for patient in patients:
        full_text = emr_client.get_all_text_content(patient)

        if full_text:
            summary = ie_task.extract_information(
                text=full_text,
                schema=PatientClinicalSummary
            )

            labelled_data.append({
                'patient_id': patient.get('id'),
                'original_data': patient,
                'extracted_summary': summary.model_dump()
            })

    # Save to file
    output_file = 'data/processed/labelled_patients.json'
    print(f"\n[2] Saving results to {output_file}...")

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(labelled_data, f, indent=2, ensure_ascii=False)

    print(f"   Saved {len(labelled_data)} labelled patient records")


def example_5_custom_filters():
    """Example 5: Using filters to get specific patient cohorts"""
    print("\n" + "=" * 80)
    print("Example 5: Filtering Patient Cohorts")
    print("=" * 80)

    emr_client = create_emr_client()

    # Example: Get patients from specific organization with chief complaints
    print("\n[1] Fetching patients from org_code '001' with chief complaints...")
    patients = emr_client.sample_patients(
        n=5,
        method='random',
        filters={
            'org_code': '001',
            'chief_complaint': '__not_null__'
        }
    )
    print(f"   Found {len(patients)} patients")

    # Example: Get patients with discharge information
    print("\n[2] Fetching patients with discharge dates...")
    patients_discharged = emr_client.sample_patients(
        n=5,
        filters={'discharge_date': '__not_null__'}
    )
    print(f"   Found {len(patients_discharged)} discharged patients")


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("EMR LLM Labelling - Complete Workflow Examples")
    print("=" * 80)
    print("\nNOTE: Make sure to:")
    print("  1. Start the EMR API server (e:/emr_llm)")
    print("  2. Configure .env with your LLM provider API keys")
    print("  3. Set EMR_API_BASE_URL in .env (default: http://localhost:8000)")
    print("\n" + "=" * 80)

    # Uncomment the examples you want to run:
    # example_1_fetch_and_ner()
    # example_2_fetch_and_ie()
    # example_3_batch_processing()
    # example_4_save_labelled_data()
    # example_5_custom_filters()

    print("\n\nUncomment the example functions to run them.")
