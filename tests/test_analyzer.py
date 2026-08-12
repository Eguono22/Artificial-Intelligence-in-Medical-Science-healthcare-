"""Unit tests for the AI analyzer module."""
import pytest

from app.ai.analyzer import analyze_symptoms, _score_to_level
from app.models.models import RiskLevel


def test_analyze_no_symptoms():
    result = analyze_symptoms(30, ["none"])
    assert result.risk_score == 0.0
    assert result.risk_level == RiskLevel.LOW
    assert result.matched_conditions == []


def test_analyze_cardiac_symptoms():
    result = analyze_symptoms(55, ["chest pain", "shortness of breath"])
    assert result.risk_score >= 0.85
    assert result.risk_level == RiskLevel.CRITICAL
    assert "Possible Cardiac Event" in result.matched_conditions


def test_analyze_respiratory_symptoms():
    result = analyze_symptoms(30, ["fever", "cough", "sore throat"])
    assert result.risk_score > 0.0
    assert "Respiratory Infection" in result.matched_conditions


def test_analyze_age_modifier_increases_risk():
    young = analyze_symptoms(25, ["fever", "cough"])
    elderly = analyze_symptoms(85, ["fever", "cough"])
    assert elderly.risk_score > young.risk_score


def test_score_to_level_boundaries():
    assert _score_to_level(0.0) == RiskLevel.LOW
    assert _score_to_level(0.34) == RiskLevel.LOW
    assert _score_to_level(0.35) == RiskLevel.MODERATE
    assert _score_to_level(0.59) == RiskLevel.MODERATE
    assert _score_to_level(0.6) == RiskLevel.HIGH
    assert _score_to_level(0.84) == RiskLevel.HIGH
    assert _score_to_level(0.85) == RiskLevel.CRITICAL
    assert _score_to_level(1.0) == RiskLevel.CRITICAL


def test_disclaimer_always_present():
    result = analyze_symptoms(40, ["headache"])
    assert "AI-generated" in result.disclaimer
    assert "medical diagnosis" in result.disclaimer


def test_recommendations_deduplicated():
    result = analyze_symptoms(30, ["fever", "fatigue", "cough"])
    recs = result.recommendations
    assert len(recs) == len(set(recs))
