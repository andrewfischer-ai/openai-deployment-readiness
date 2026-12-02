from unittest.mock import patch

from src.investment_approval_workflow import (
    evaluate_investment,
    can_proceed,
)


INVESTMENT = {
    "monthly_hours": 80,
    "hourly_rate": 100,
    "automation_percentage": 0.5,
    "implementation_cost": 30000,
    "annual_maintenance": 5000,
}


def test_rejected_investment_cannot_proceed():

    with patch("builtins.input", return_value="no"):
        result = evaluate_investment(
            "Investment B",
            INVESTMENT,
        )

    assert result["status"] == "rejected"
    assert result["approval"]["approved"] is False
    assert can_proceed(result) is False


def test_approved_investment_can_proceed():

    with patch("builtins.input", return_value="yes"):
        result = evaluate_investment(
            "Investment B",
            INVESTMENT,
        )

    assert result["status"] == "approved"
    assert result["approval"]["approved"] is True
    assert can_proceed(result) is True


def test_missing_approval_cannot_proceed():

    result = {
        "investment": "Investment B",
        "status": "pending",
    }

    assert can_proceed(result) is False


def test_rejected_status_cannot_be_overridden():

    result = {
        "investment": "Investment B",
        "status": "rejected",
        "approval": {
            "approved": True,
        },
    }

    assert can_proceed(result) is False