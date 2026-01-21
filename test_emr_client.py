"""
Test script for EMR client to verify data fetching
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data.emr_client import create_emr_client
import json

def test_basic_connection():
    """Test basic connection to EMR API"""
    print("=" * 60)
    print("TEST 1: Basic Connection Test")
    print("=" * 60)

    try:
        client = create_emr_client(base_url='http://localhost:18000')
        print("✓ EMR client created successfully")
        return client
    except Exception as e:
        print(f"✗ Failed to create client: {e}")
        return None

def test_sample_patients(client):
    """Test sampling patients without filters"""
    print("\n" + "=" * 60)
    print("TEST 2: Sample Patients (n=2, random)")
    print("=" * 60)

    try:
        patients = client.sample_patients(n=2, method='random')
        print(f"✓ Successfully fetched {len(patients)} patients")

        if patients:
            print(f"\nFirst patient keys: {list(patients[0].keys())}")
            print(f"Patient ID: {patients[0].get('id')}")
            print(f"Patient Name: {patients[0].get('name')}")
            print(f"Gender: {patients[0].get('gender')}")
            print(f"Chief Complaint: {patients[0].get('chief_complaint', 'N/A')[:100]}...")

        return patients
    except Exception as e:
        print(f"✗ Failed to sample patients: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_filtered_patients(client):
    """Test sampling with chief_complaint not null filter"""
    print("\n" + "=" * 60)
    print("TEST 3: Sample with Filter (chief_complaint not null)")
    print("=" * 60)

    try:
        patients = client.sample_patients(
            n=5,
            method='random',
            filters={'chief_complaint': '__not_null__'}
        )
        print(f"✓ Successfully fetched {len(patients)} patients with chief_complaint")

        # Verify all have chief_complaint
        all_have_complaint = all(p.get('chief_complaint') for p in patients)
        if all_have_complaint:
            print("✓ All patients have chief_complaint field populated")
        else:
            print("✗ Some patients missing chief_complaint")

        # Show sample complaints
        print("\nSample chief complaints:")
        for i, patient in enumerate(patients[:3], 1):
            complaint = patient.get('chief_complaint', 'N/A')
            print(f"  {i}. {complaint[:80]}...")

        return patients
    except Exception as e:
        print(f"✗ Failed to sample with filter: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_get_patient_texts(client, patients):
    """Test extracting text fields from patients"""
    print("\n" + "=" * 60)
    print("TEST 4: Extract Patient Texts")
    print("=" * 60)

    if not patients:
        print("✗ No patients to extract texts from")
        return

    try:
        patient_texts = client.get_patient_texts(patients)
        print(f"✓ Extracted texts from {len(patient_texts)} patients")

        if patient_texts:
            first = patient_texts[0]
            print(f"\nPatient ID: {first['patient_id']}")
            print(f"Text fields extracted: {list(first['texts'].keys())}")

            # Show one text field
            if first['texts']:
                field_name = list(first['texts'].keys())[0]
                text_value = first['texts'][field_name]
                print(f"\n{field_name}: {text_value[:100]}...")

        return patient_texts
    except Exception as e:
        print(f"✗ Failed to extract texts: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_get_all_text_content(client, patients):
    """Test extracting all text content from a patient"""
    print("\n" + "=" * 60)
    print("TEST 5: Extract All Text Content")
    print("=" * 60)

    if not patients:
        print("✗ No patients to extract content from")
        return

    try:
        all_text = client.get_all_text_content(patients[0])
        print(f"✓ Extracted all text content ({len(all_text)} characters)")
        print(f"\nFirst 200 characters:\n{all_text[:200]}...")

        return all_text
    except Exception as e:
        print(f"✗ Failed to extract all text: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    print("\n" + "=" * 60)
    print("EMR CLIENT TEST SUITE")
    print("=" * 60)

    # Test 1: Create client
    client = test_basic_connection()
    if not client:
        print("\n✗ Cannot proceed without client connection")
        return

    # Test 2: Sample patients
    patients = test_sample_patients(client)

    # Test 3: Sample with filter
    filtered_patients = test_filtered_patients(client)

    # Test 4: Extract patient texts
    if filtered_patients:
        test_get_patient_texts(client, filtered_patients)

    # Test 5: Extract all text content
    if filtered_patients:
        test_get_all_text_content(client, filtered_patients)

    print("\n" + "=" * 60)
    print("TEST SUITE COMPLETE")
    print("=" * 60)

if __name__ == '__main__':
    main()
