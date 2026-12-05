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