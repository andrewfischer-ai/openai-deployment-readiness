from src.financial_tool_executor import execute_financial_tool


def test_valid_financial_inputs():

    result = execute_financial_tool({
        "monthly_hours": 40,
        "hourly_rate": 125,
        "automation_percentage": 0.6,
        "implementation_cost": 12000,
        "annual_maintenance": 2000
    })

    assert result["status"] == "success"

    assert result["results"]["annual_hours_saved"] == 288

    assert result["results"]["first_year_net_benefit"] == 22000

    assert round(result["results"]["payback_months"], 2) == 4.24


def test_invalid_financial_inputs():

    result = execute_financial_tool({
        "monthly_hours": 40,
        "hourly_rate": -125,
        "automation_percentage": 1.5,
        "implementation_cost": 12000,
        "annual_maintenance": 2000
    })

    assert result["status"] == "validation_error"

    error_fields = [
        error["field"]
        for error in result["errors"]
    ]

    assert "hourly_rate" in error_fields
    assert "automation_percentage" in error_fields


def test_missing_financial_inputs():

    result = execute_financial_tool({
        "implementation_cost": 50000
    })

    assert result["status"] == "validation_error"

    assert len(result["errors"]) == 4