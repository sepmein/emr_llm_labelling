"""
Pydantic Models for EMR Data and Task Outputs

These models define the structure for:
- EMR data entities
- NER (Named Entity Recognition) outputs
- IE (Information Extraction) outputs
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class Entity(BaseModel):
    """Named entity extracted from text"""
    text: str = Field(description="The entity text")
    label: str = Field(description="Entity type/label")
    start: int = Field(description="Start position in text")
    end: int = Field(description="End position in text")
    confidence: Optional[float] = Field(default=None, description="Confidence score")


class NERResult(BaseModel):
    """Result of Named Entity Recognition task"""
    text: str = Field(description="Original text")
    entities: List[Entity] = Field(description="Extracted entities")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")


class ExtractedInfo(BaseModel):
    """Base class for extracted information"""
    source_text: str = Field(description="Source text from which info was extracted")
    confidence: Optional[float] = Field(default=None, description="Confidence score")


# Example IE models - these should be customized based on specific tasks
class MedicalCondition(BaseModel):
    """Extracted medical condition information"""
    condition_name: str = Field(description="Name of the medical condition")
    severity: Optional[str] = Field(default=None, description="Severity level")
    onset_date: Optional[str] = Field(default=None, description="When condition started")
    status: Optional[str] = Field(default=None, description="Current status (active, resolved, etc.)")


class Medication(BaseModel):
    """Extracted medication information"""
    medication_name: str = Field(description="Name of the medication")
    dosage: Optional[str] = Field(default=None, description="Dosage information")
    frequency: Optional[str] = Field(default=None, description="How often taken")
    route: Optional[str] = Field(default=None, description="Route of administration")


class IEResult(BaseModel):
    """Result of Information Extraction task"""
    source_text: str = Field(description="Original text")
    extracted_data: Dict[str, Any] = Field(description="Extracted structured data")
    metadata: Optional[Dict[str, Any]] = Field(default=None, description="Additional metadata")
