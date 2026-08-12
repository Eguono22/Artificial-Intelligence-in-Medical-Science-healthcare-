"""
AI analysis engine for healthcare data.

Uses rule/inference-based reasoning from the knowledge base to:
- Match reported symptoms to known conditions
- Calculate a risk score adjusted by patient age
- Generate actionable, explainable recommendations

DISCLAIMER: This engine provides decision-support only and does NOT
constitute a medical diagnosis or professional medical advice.
"""
from typing import List

from app.knowledge_base.rules import (
    CONDITION_RULES,
    DISCLAIMER,
    get_age_modifier,
)
from app.models.models import RiskLevel
from app.schemas.schemas import HealthInsightResponse


def _normalize(text: str) -> str:
    return text.lower().strip()


def analyze_symptoms(age: int, symptoms: List[str]) -> HealthInsightResponse:
    """
    Analyze a patient's reported symptoms and return risk insights.

    Args:
        age: Patient age in years.
        symptoms: List of symptom strings reported by the patient.

    Returns:
        HealthInsightResponse with risk score, level, matched conditions,
        recommendations, and a mandatory disclaimer.
    """
    normalized_symptoms = [_normalize(s) for s in symptoms]
    age_modifier = get_age_modifier(age)

    matched_conditions: List[str] = []
    all_recommendations: List[str] = []
    max_raw_weight = 0.0

    for rule in CONDITION_RULES:
        matched_keywords = [
            kw for kw in rule.keywords
            if any(kw == sym or kw in sym.split() or all(w in sym.split() for w in kw.split()) for sym in normalized_symptoms)
        ]
        if matched_keywords:
            matched_conditions.append(rule.name)
            all_recommendations.extend(rule.recommendations)
            if rule.risk_weight > max_raw_weight:
                max_raw_weight = rule.risk_weight

    # Apply age modifier and clamp to [0, 1]
    risk_score = min(max_raw_weight + age_modifier, 1.0) if matched_conditions else 0.0

    # Deduplicate recommendations while preserving order
    seen: set = set()
    unique_recommendations: List[str] = []
    for rec in all_recommendations:
        if rec not in seen:
            seen.add(rec)
            unique_recommendations.append(rec)

    risk_level = _score_to_level(risk_score)

    return HealthInsightResponse(
        risk_score=round(risk_score, 3),
        risk_level=risk_level,
        matched_conditions=matched_conditions,
        recommendations=unique_recommendations,
        disclaimer=DISCLAIMER,
    )


def _score_to_level(score: float) -> RiskLevel:
    if score >= 0.85:
        return RiskLevel.CRITICAL
    if score >= 0.6:
        return RiskLevel.HIGH
    if score >= 0.35:
        return RiskLevel.MODERATE
    return RiskLevel.LOW
