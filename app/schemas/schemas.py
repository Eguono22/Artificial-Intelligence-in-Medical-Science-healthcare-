"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator

from app.models.models import RiskLevel


# --- User schemas ---

class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)


class UserRead(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# --- Health assessment schemas ---

class SymptomInput(BaseModel):
    age: int = Field(..., ge=0, le=130, description="Patient age in years")
    symptoms: List[str] = Field(..., min_length=1, description="List of reported symptoms")
    medical_history: Optional[List[str]] = Field(
        default=None, description="Known medical conditions"
    )

    @field_validator("symptoms")
    @classmethod
    def symptoms_not_empty(cls, v: List[str]) -> List[str]:
        cleaned = [s.strip() for s in v if s.strip()]
        if not cleaned:
            raise ValueError("At least one non-empty symptom is required")
        return cleaned


class AssessmentInsights(BaseModel):
    matched_conditions: List[str]
    recommendations: List[str]


class AssessmentRead(BaseModel):
    id: int
    age: int
    symptoms: List[str]
    risk_score: float
    risk_level: RiskLevel
    insights: AssessmentInsights
    disclaimer: str
    created_at: datetime

    @field_validator("symptoms", mode="before")
    @classmethod
    def parse_symptoms(cls, v):
        if isinstance(v, str):
            import json
            return json.loads(v)
        return v

    @field_validator("insights", mode="before")
    @classmethod
    def parse_insights(cls, v):
        if isinstance(v, str):
            import json
            return json.loads(v)
        return v

    model_config = {"from_attributes": True}


# --- Knowledge base schemas ---

class KnowledgeEntryCreate(BaseModel):
    category: str = Field(..., min_length=2, max_length=100)
    name: str = Field(..., min_length=2, max_length=255)
    description: str = Field(..., min_length=5)
    risk_weight: float = Field(default=0.0, ge=0.0, le=1.0)


class KnowledgeEntryRead(BaseModel):
    id: int
    category: str
    name: str
    description: str
    risk_weight: float
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Health insight schemas ---

class HealthInsightResponse(BaseModel):
    risk_score: float
    risk_level: RiskLevel
    matched_conditions: List[str]
    recommendations: List[str]
    disclaimer: str
