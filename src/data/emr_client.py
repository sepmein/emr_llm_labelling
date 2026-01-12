"""
EMR Data Fetching Module

Integrates with the EMR LLM Data Sampling API to fetch patient records.
API Documentation: e:/emr_llm/README.md
"""

from typing import List, Dict, Any, Optional, Literal
import requests
import os
from dotenv import load_dotenv

load_dotenv()


class EMRDataClient:
    """Client for fetching EMR data from the sampling API"""

    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None
    ):
        """
        Initialize EMR data client.

        Args:
            base_url: Base URL of the EMR API (default: from .env EMR_API_BASE_URL)
            api_key: API key for authentication (default: from .env EMR_API_KEY)
        """
        self.base_url = (base_url or os.getenv('EMR_API_BASE_URL', 'http://localhost:8000')).rstrip('/')
        self.api_key = api_key or os.getenv('EMR_API_KEY')
        self.session = requests.Session()

        if self.api_key:
            self.session.headers.update({'Authorization': f'Bearer {self.api_key}'})

    def sample_patients(
        self,
        n: int = 5,
        method: Literal['random', 'first-n', 'last-n', 'systematic'] = 'random',
        step: Optional[int] = None,
        schema: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Sample patient records from the EMR database.

        Args:
            n: Sample size (1-1000)
            method: Sampling method ('random', 'first-n', 'last-n', 'systematic')
            step: Step size for systematic sampling
            schema: Database schema name (default: emr_back)
            filters: Filters on patient table. Supports equality and null checks.
                    Use "__not_null__" or "__null__" for null checks.
                    Example: {"org_code": "001", "chief_complaint": "__not_null__"}

        Returns:
            List of patient records with nested medical data

        Raises:
            requests.HTTPError: If the API request fails
        """
        params = {
            'n': n,
            'method': method
        }

        if step is not None:
            params['step'] = step

        if schema:
            params['schema'] = schema

        if filters:
            import json
            params['filters'] = json.dumps(filters)

        response = self.session.get(
            f'{self.base_url}/sample',
            params=params
        )
        response.raise_for_status()

        return response.json()

    def get_patient_texts(
        self,
        patients: List[Dict[str, Any]],
        text_fields: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """
        Extract text fields from patient records for labelling.

        Args:
            patients: List of patient records from sample_patients()
            text_fields: List of field paths to extract (e.g., ['chief_complaint', 'emr_admission_info.0.admission_diagnosis'])
                        If None, extracts common text fields

        Returns:
            List of dictionaries with patient_id and extracted texts
        """
        if text_fields is None:
            # Default text fields commonly used for NER/IE
            text_fields = [
                'chief_complaint',
                'present_illness',
                'past_history',
                'physical_exam',
                'diagnosis',
            ]

        results = []
        for patient in patients:
            patient_texts = {
                'patient_id': patient.get('id'),
                'texts': {}
            }

            for field_path in text_fields:
                value = self._get_nested_field(patient, field_path)
                if value:
                    patient_texts['texts'][field_path] = value

            results.append(patient_texts)

        return results

    def _get_nested_field(self, data: Dict[str, Any], field_path: str) -> Any:
        """
        Get a nested field from a dictionary using dot notation.

        Args:
            data: Dictionary to search
            field_path: Dot-separated path (e.g., 'emr_admission_info.0.admission_diagnosis')

        Returns:
            Field value or None if not found
        """
        parts = field_path.split('.')
        current = data

        for part in parts:
            if isinstance(current, dict):
                current = current.get(part)
            elif isinstance(current, list):
                try:
                    index = int(part)
                    current = current[index] if index < len(current) else None
                except (ValueError, IndexError):
                    return None
            else:
                return None

            if current is None:
                return None

        return current

    def get_all_text_content(
        self,
        patient: Dict[str, Any],
        exclude_fields: Optional[List[str]] = None
    ) -> str:
        """
        Extract all text content from a patient record.

        Args:
            patient: Patient record dictionary
            exclude_fields: List of field names to exclude (e.g., ['id', 'patient_id'])

        Returns:
            Concatenated text content from all text fields
        """
        if exclude_fields is None:
            exclude_fields = ['id', 'patient_id', 'org_code']

        texts = []
        self._extract_text_recursive(patient, texts, exclude_fields)
        return '\n\n'.join(texts)

    def _extract_text_recursive(
        self,
        obj: Any,
        texts: List[str],
        exclude_fields: List[str]
    ):
        """Recursively extract text from nested structures"""
        if isinstance(obj, dict):
            for key, value in obj.items():
                if key not in exclude_fields:
                    self._extract_text_recursive(value, texts, exclude_fields)
        elif isinstance(obj, list):
            for item in obj:
                self._extract_text_recursive(item, texts, exclude_fields)
        elif isinstance(obj, str) and obj.strip():
            texts.append(obj.strip())


# Convenience function
def create_emr_client(
    base_url: Optional[str] = None,
    api_key: Optional[str] = None
) -> EMRDataClient:
    """
    Create an EMR data client instance.

    Args:
        base_url: Base URL of the EMR API
        api_key: API key for authentication

    Returns:
        EMRDataClient instance
    """
    return EMRDataClient(base_url=base_url, api_key=api_key)
