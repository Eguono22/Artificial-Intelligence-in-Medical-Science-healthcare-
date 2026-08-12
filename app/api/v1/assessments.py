"""Health assessment routes: symptom analysis and history."""
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.v1.deps import get_current_user
from app.db.database import get_db
from app.models.models import User
from app.schemas.schemas import SymptomInput, AssessmentRead, HealthInsightResponse
from app.ai.analyzer import analyze_symptoms
from app.services.assessment_service import create_assessment, get_user_assessments

router = APIRouter(prefix="/assessments", tags=["assessments"])


@router.post("/analyze", response_model=HealthInsightResponse)
def analyze(
    payload: SymptomInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Analyze reported symptoms and return AI-generated health insights.

    **DISCLAIMER**: Results are for decision-support only and do not
    constitute medical diagnosis or professional medical advice.
    """
    insight = analyze_symptoms(payload.age, payload.symptoms)
    create_assessment(
        db,
        user_id=current_user.id,
        age=payload.age,
        symptoms=payload.symptoms,
        insight=insight,
    )
    return insight


@router.get("/history", response_model=List[AssessmentRead])
def history(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve assessment history for the authenticated user."""
    return get_user_assessments(db, current_user.id, skip=skip, limit=limit)
