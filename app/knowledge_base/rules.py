"""
Knowledge base: rule and inference-based healthcare reasoning.

This module provides a curated set of medical knowledge rules used to
match patient-reported symptoms to known conditions and calculate risk scores.

DISCLAIMER: This is decision-support tooling only and does NOT constitute
medical diagnosis or professional medical advice.
"""
from dataclasses import dataclass, field
from typing import List, Dict


DISCLAIMER = (
    "IMPORTANT: This output is AI-generated decision-support information only. "
    "It does NOT constitute a medical diagnosis or replace professional medical advice. "
    "Always consult a qualified healthcare provider for any health concerns."
)


@dataclass
class ConditionRule:
    """A rule mapping symptom keywords to a clinical condition with a risk weight."""
    name: str
    keywords: List[str]
    risk_weight: float  # 0.0 – 1.0
    recommendations: List[str]


# Curated knowledge base of condition rules
CONDITION_RULES: List[ConditionRule] = [
    ConditionRule(
        name="Possible Cardiac Event",
        keywords=["chest pain", "chest tightness", "shortness of breath", "arm pain", "jaw pain"],
        risk_weight=0.9,
        recommendations=[
            "Seek emergency medical care immediately.",
            "Call emergency services (911) if symptoms are severe.",
            "Do not drive yourself to the hospital.",
        ],
    ),
    ConditionRule(
        name="Respiratory Infection",
        keywords=["fever", "cough", "sore throat", "runny nose", "congestion", "fatigue"],
        risk_weight=0.4,
        recommendations=[
            "Rest and stay hydrated.",
            "Monitor temperature; seek care if fever exceeds 39.5°C (103°F).",
            "Consider consulting a physician if symptoms persist beyond 7 days.",
        ],
    ),
    ConditionRule(
        name="Possible Stroke",
        keywords=["sudden headache", "facial drooping", "arm weakness", "speech difficulty",
                  "vision problems", "confusion"],
        risk_weight=0.95,
        recommendations=[
            "Call emergency services immediately (FAST: Face, Arms, Speech, Time).",
            "Do not give food or water.",
            "Note the time symptoms started.",
        ],
    ),
    ConditionRule(
        name="Hypertension Risk",
        keywords=["headache", "dizziness", "blurred vision", "nosebleed", "palpitations"],
        risk_weight=0.55,
        recommendations=[
            "Monitor blood pressure regularly.",
            "Reduce sodium intake and manage stress.",
            "Consult a physician for blood pressure evaluation.",
        ],
    ),
    ConditionRule(
        name="Diabetes Indicators",
        keywords=["increased thirst", "frequent urination", "fatigue", "blurred vision",
                  "slow healing", "tingling"],
        risk_weight=0.6,
        recommendations=[
            "Monitor blood glucose levels.",
            "Maintain a balanced diet low in refined sugars.",
            "Schedule a fasting glucose test with your physician.",
        ],
    ),
    ConditionRule(
        name="Mental Health Concern",
        keywords=["anxiety", "depression", "hopelessness", "sleep problems", "mood swings",
                  "panic", "stress"],
        risk_weight=0.5,
        recommendations=[
            "Speak with a mental health professional.",
            "Practice mindfulness, regular sleep, and physical activity.",
            "Contact a crisis helpline if you feel unsafe: 988 (US) or local equivalent.",
        ],
    ),
    ConditionRule(
        name="Gastrointestinal Issue",
        keywords=["nausea", "vomiting", "abdominal pain", "diarrhea", "bloating", "cramps"],
        risk_weight=0.35,
        recommendations=[
            "Stay hydrated with clear fluids.",
            "Avoid spicy, fatty, or dairy-heavy foods temporarily.",
            "Seek care if symptoms are severe, bloody, or last more than 48 hours.",
        ],
    ),
    ConditionRule(
        name="Allergic Reaction",
        keywords=["rash", "hives", "swelling", "itching", "sneezing", "watery eyes"],
        risk_weight=0.45,
        recommendations=[
            "Identify and avoid the allergen.",
            "Over-the-counter antihistamines may relieve mild symptoms.",
            "Seek emergency care for throat swelling or difficulty breathing (anaphylaxis).",
        ],
    ),
]

AGE_RISK_MODIFIERS: Dict[str, float] = {
    "pediatric": 0.1,   # age 0–12
    "adolescent": 0.05,  # age 13–17
    "adult": 0.0,        # age 18–59
    "senior": 0.15,      # age 60–79
    "elderly": 0.25,     # age 80+
}


def get_age_modifier(age: int) -> float:
    if age <= 12:
        return AGE_RISK_MODIFIERS["pediatric"]
    if age <= 17:
        return AGE_RISK_MODIFIERS["adolescent"]
    if age <= 59:
        return AGE_RISK_MODIFIERS["adult"]
    if age <= 79:
        return AGE_RISK_MODIFIERS["senior"]
    return AGE_RISK_MODIFIERS["elderly"]
