from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SourceEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    page: Optional[int] = Field(default=None, description="1-based page number")
    snippet: str = Field(default="", description="Supporting source snippet")


class MedicationItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    raw_name: str
    normalized_name: Optional[str] = None
    dose: Optional[str] = None
    frequency: Optional[str] = None
    route: Optional[str] = None
    status: Optional[str] = None
    confidence: float = 0.0
    evidence: List[SourceEvidence] = Field(default_factory=list)


class AllergyItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    raw_name: str
    normalized_name: Optional[str] = None
    reaction: Optional[str] = None
    severity: Optional[str] = None
    confidence: float = 0.0
    evidence: List[SourceEvidence] = Field(default_factory=list)


class PMHItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    raw_name: str
    normalized_name: Optional[str] = None
    status: Optional[str] = None
    onset: Optional[str] = None
    confidence: float = 0.0
    evidence: List[SourceEvidence] = Field(default_factory=list)


class SymptomItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    raw_name: str
    normalized_name: Optional[str] = None
    duration: Optional[str] = None
    frequency: Optional[str] = None
    severity: Optional[str] = None
    modifiers: Optional[str] = None
    confidence: float = 0.0
    evidence: List[SourceEvidence] = Field(default_factory=list)


class IntakeExtraction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    patient_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    chief_complaint: Optional[str] = None
    medications: List[MedicationItem] = Field(default_factory=list)
    allergies: List[AllergyItem] = Field(default_factory=list)
    pmh: List[PMHItem] = Field(default_factory=list)
    symptom_history: List[SymptomItem] = Field(default_factory=list)
    extractor_notes: List[str] = Field(default_factory=list)

    @field_validator("medications", "allergies", "pmh", "symptom_history")
    @classmethod
    def ensure_list(cls, value: List) -> List:
        return value or []


class ReviewOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    file_name: str
    parser_backend: str
    ocr_applied: Optional[bool] = None
    parser_notes: List[str] = Field(default_factory=list)
    raw_text_preview: str
    extraction: IntakeExtraction
    note_draft: str
    quality_flags: List[str] = Field(default_factory=list)
