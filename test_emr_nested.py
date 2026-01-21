"""
Test script for EMR client with proper nested field access
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.data.emr_client import create_emr_client
import json

def test_filtered_patients_with_nested_access():
    """Test sampling with chief_complaint not null filter and verify nested access"""
    print("=" * 60)
    print("EMR CLIENT TEST - Nested Field Access")
    print("=" * 60)

    # Create client with correct port
    client = create_emr_client(base_url='http://localhost:18000')
    print("✓ EMR client created successfully\n")

    # Test 1: Sample with filter
    print("TEST 1: Sample patients with chief_complaint filter")
    print("-" * 60)
    try:
        patients = client.sample_patients(
            n=5,
            method='random',
            filters={'chief_complaint': '__not_null__'}
        )
        print(f"✓ Successfully fetched {len(patients)} patients\n")

        # Check nested structure
        for i, patient in enumerate(patients[:3], 1):
            print(f"Patient {i} (ID: {patient.get('id')})")
            print(f"  Top-level keys: {len(patient.keys())} fields")

            # Check emr_activity_info
            activities = patient.get('emr_activity_info', [])
            print(f"  emr_activity_info: {len(activities)} activities")

            if activities:
                for j, activity in enumerate(activities[:2], 1):
                    complaint = activity.get('chief_complaint') or 'N/A'
                    present_illness = activity.get('present_illness_his') or 'N/A'
                    print(f"    Activity {j}:")
                    complaint_display = complaint[:60] if len(complaint) > 60 else complaint
                    illness_display = present_illness[:60] if len(present_illness) > 60 else present_illness
                    print(f"      Chief Complaint: {complaint_display}...")
                    print(f"      Present Illness: {illness_display}...")
            print()

    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return

    # Test 2: Use get_patient_texts with nested field paths
    print("\nTEST 2: Extract nested text fields")
    print("-" * 60)
    try:
        # Define nested field paths
        text_fields = [
            'emr_activity_info.0.chief_complaint',
            'emr_activity_info.0.present_illness_his',
            'emr_activity_info.0.physical_examination',
            'emr_activity_info.0.wm_disease_name',
        ]

        patient_texts = client.get_patient_texts(patients, text_fields=text_fields)
        print(f"✓ Extracted texts from {len(patient_texts)} patients\n")

        for i, pt in enumerate(patient_texts[:2], 1):
            print(f"Patient {i} (ID: {pt['patient_id']})")
            print(f"  Extracted fields: {list(pt['texts'].keys())}")
            for field, value in pt['texts'].items():
                if value:
                    print(f"    {field}: {value[:50]}...")
            print()

    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()
        return

    # Test 3: Extract all text content
    print("\nTEST 3: Extract all text content from first patient")
    print("-" * 60)
    try:
        all_text = client.get_all_text_content(patients[0])
        print(f"✓ Extracted {len(all_text)} characters of text\n")
        print("First 300 characters:")
        print(all_text[:300])
        print("...")

    except Exception as e:
        print(f"✗ Failed: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)

if __name__ == '__main__':
    test_filtered_patients_with_nested_access()
