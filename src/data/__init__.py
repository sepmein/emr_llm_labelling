"""
Data Module

Handles fetching and processing EMR data from the API.
Integrates with the EMR LLM Data Sampling API (e:/emr_llm)
"""

from .emr_client import EMRDataClient, create_emr_client

__all__ = ['EMRDataClient', 'create_emr_client']
