"""CRUD operations for HealthAssessment model."""
import json
from sqlalchemy.orm import Session

from app.models.models import HealthAssessment
from app.schemas.schemas import HealthInsightResponse


def create_assessment(
    db: Session,
    user_id: int,
    age: int,
    symptoms: list[str],
    insight: HealthInsightResponse,
) -> HealthAssessment:
    record = HealthAssessment(
        user_id=user_id,
        age=age,
        symptoms=json.dumps(symptoms),
        risk_score=insight.risk_score,
        risk_level=insight.risk_level,
        insights=json.dumps(
            {
                "matched_conditions": insight.matched_conditions,
                "recommendations": insight.recommendations,
            }
        ),
        disclaimer=insight.disclaimer,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_user_assessments(
    db: Session, user_id: int, skip: int = 0, limit: int = 20
) -> list[HealthAssessment]:
    return (
        db.query(HealthAssessment)
        .filter(HealthAssessment.user_id == user_id)
        .order_by(HealthAssessment.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
