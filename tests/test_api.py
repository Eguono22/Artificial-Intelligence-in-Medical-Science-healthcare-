"""Integration tests for auth and assessment API endpoints."""
import pytest


def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_register_user(client):
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "newuser@example.com",
            "full_name": "New User",
            "password": "password123",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "newuser@example.com"
    assert "hashed_password" not in data


def test_register_duplicate_email(client):
    payload = {
        "email": "dup@example.com",
        "full_name": "Dup User",
        "password": "password123",
    }
    client.post("/api/v1/auth/register", json=payload)
    resp = client.post("/api/v1/auth/register", json=payload)
    assert resp.status_code == 400


def test_login_success(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "login@example.com", "full_name": "Login User", "password": "mypassword"},
    )
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "mypassword"},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_wrong_password(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "wrong@example.com", "full_name": "Wrong", "password": "correct"},
    )
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "wrong@example.com", "password": "wrong"},
    )
    assert resp.status_code == 401


def test_register_login_long_password(client):
    long_password = "a" * 100
    client.post(
        "/api/v1/auth/register",
        json={"email": "longpw@example.com", "full_name": "Long PW", "password": long_password},
    )
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "longpw@example.com", "password": long_password},
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_analyze_requires_auth(client):
    resp = client.post(
        "/api/v1/assessments/analyze",
        json={"age": 30, "symptoms": ["fever"]},
    )
    assert resp.status_code == 401


def test_analyze_symptoms(client, auth_headers):
    resp = client.post(
        "/api/v1/assessments/analyze",
        json={"age": 45, "symptoms": ["chest pain", "shortness of breath"]},
        headers=auth_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "risk_score" in data
    assert "risk_level" in data
    assert "disclaimer" in data
    assert "AI-generated" in data["disclaimer"]


def test_assessment_history(client, auth_headers):
    client.post(
        "/api/v1/assessments/analyze",
        json={"age": 30, "symptoms": ["cough"]},
        headers=auth_headers,
    )
    resp = client.get("/api/v1/assessments/history", headers=auth_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
    assert len(resp.json()) >= 1


def test_symptom_validation_empty_list(client, auth_headers):
    resp = client.post(
        "/api/v1/assessments/analyze",
        json={"age": 30, "symptoms": []},
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_symptom_validation_invalid_age(client, auth_headers):
    resp = client.post(
        "/api/v1/assessments/analyze",
        json={"age": 200, "symptoms": ["fever"]},
        headers=auth_headers,
    )
    assert resp.status_code == 422


def test_knowledge_base_crud(client, auth_headers):
    resp = client.post(
        "/api/v1/knowledge/",
        json={
            "category": "symptom",
            "name": "Fever",
            "description": "Elevated body temperature",
            "risk_weight": 0.4,
        },
        headers=auth_headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Fever"

    list_resp = client.get("/api/v1/knowledge/", headers=auth_headers)
    assert list_resp.status_code == 200
    assert any(e["name"] == "Fever" for e in list_resp.json())
