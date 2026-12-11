import pytest
from fastapi.testclient import TestClient
from src.api import app
from src import database

client = TestClient(app)

@pytest.fixture(autouse=True)
def configure_test_authentication(monkeypatch):
    """Configure fictional credentials for each API test."""

    monkeypatch.setenv(
        "NORTHLINE_ENGINEER_KEY",
        "test-engineer-key"
    )

    monkeypatch.setenv(
        "NORTHLINE_PM_KEY",
        "test-program-manager-key"
    )

def test_valid_business_case():

    response = client.post(
        "/calculate",
        headers={"X-API-Key": "test-engineer-key"},
        json={
            "monthly_hours": 40,
            "hourly_rate": 125,
            "automation_percentage": 0.60,
            "implementation_cost": 12000,
            "annual_maintenance": 2000
        }
    )

    assert response.status_code == 200

    results = response.json()

    assert results["annual_hours_saved"] == 288
    assert results["annual_gross_value"] == 36000
    assert results["annual_net_value"] == 34000
    assert results["first_year_net_benefit"] == 22000
    assert round(results["payback_months"], 2) == 4.24


def test_invalid_automation_percentage():

    response = client.post(
        "/calculate",
        headers={"X-API-Key": "test-engineer-key"},
        json={
            "monthly_hours": 40,
            "hourly_rate": 125,
            "automation_percentage": 1.5,
            "implementation_cost": 12000,
            "annual_maintenance": 2000
        }
    )

    assert response.status_code == 422

def test_retrieve_business_case(tmp_path, monkeypatch):

    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_business_cases.db"
    )

    database.initialize_database()

    case_id = database.save_business_case(
        title="Financial Reporting Automation",
        description="Fictional test case",
        assumptions={
            "monthly_hours": 40,
            "hourly_rate": 125,
            "automation_percentage": 0.60,
            "implementation_cost": 12000,
            "annual_maintenance": 2000
        },
        results={
            "annual_hours_saved": 288,
            "annual_gross_value": 36000,
            "annual_net_value": 34000,
            "first_year_net_benefit": 22000,
            "payback_months": 4.24
        },
        owner_id="bob"
    )

    # Bob retrieves his own business case.
    response = client.get(
        f"/business-cases/{case_id}",
        headers={"X-API-Key": "test-program-manager-key"}
    )

    assert response.status_code == 200

    results = response.json()

    assert results["id"] == case_id
    assert results["title"] == "Financial Reporting Automation"
    assert results["annual_hours_saved"] == 288
    assert results["first_year_net_benefit"] == 22000

    # Alice attempts to retrieve Bob's business case.
    response = client.get(
        f"/business-cases/{case_id}",
        headers={"X-API-Key": "test-engineer-key"}
    )

    assert response.status_code == 404

def test_missing_business_case():

    response = client.get(
        "/business-cases/999999",
        headers={"X-API-Key": "test-program-manager-key"}
    )

    assert response.status_code == 404

    assert response.json()["detail"] == "Business case not found"

def test_calculate_requires_authentication():

    response = client.post(
        "/calculate",
        json={
            "monthly_hours": 40,
            "hourly_rate": 125,
            "automation_percentage": 0.60,
            "implementation_cost": 12000,
            "annual_maintenance": 2000
        }
    )

    assert response.status_code == 401


def test_invalid_api_key_rejected():

    response = client.get(
        "/business-cases/3",
        headers={"X-API-Key": "invalid-key"}
    )

    assert response.status_code == 401


def test_saved_business_cases_require_authentication():

    response = client.get("/business-cases/3")

    assert response.status_code == 401

def test_evaluate_investment(tmp_path, monkeypatch):

    # Use an isolated test database.
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test_investments.db"
    )

    # Simulate the AI policy response.
    monkeypatch.setattr(
        "src.investment_service.answer_question",
        lambda question, user_role: (
            f"Simulated policy guidance for {user_role}."
        )
    )

    # Submit an authenticated investment request.
    response = client.post(
        "/evaluate-investment",
        headers={"X-API-Key": "test-program-manager-key"},
        json={
            "investment_name": "Financial Reporting Automation",
            "description": "Fictional integration test",
            "monthly_hours": 80,
            "hourly_rate": 125,
            "automation_percentage": 0.60,
            "implementation_cost": 25000,
            "annual_maintenance": 3000
        }
    )

    assert response.status_code == 200

    result = response.json()

    # Verify financial calculations.
    assert result["status"] == "evaluation_complete"
    assert result["financial_results"]["annual_hours_saved"] == 576
    assert result["financial_results"]["annual_net_value"] == 69000
    assert result["financial_results"]["first_year_net_benefit"] == 44000

    # Verify approval requirements.
    assert result["approval"]["status"] == "pending_approval"
    assert result["approval"]["approved"] is False

    # Verify authenticated role reaches the policy assistant.
    assert result["policy_guidance"] == (
        "Simulated policy guidance for program_manager."
    )

    # Verify database persistence and ownership.
    case_id = result["business_case_id"]

    record = database.get_business_case(case_id, "bob")

    assert record is not None
    assert record["annual_net_value"] == 69000
    assert database.get_business_case(case_id, "alice") is None

def test_evaluate_investment_requires_authentication():

    response = client.post(
        "/evaluate-investment",
        json={
            "investment_name": "Financial Reporting Automation",
            "description": "Unauthenticated test",
            "monthly_hours": 80,
            "hourly_rate": 125,
            "automation_percentage": 0.60,
            "implementation_cost": 25000,
            "annual_maintenance": 3000
        }
    )

    assert response.status_code == 401