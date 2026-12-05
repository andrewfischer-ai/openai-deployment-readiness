import sqlite3

from src import database


def test_users_cannot_read_each_others_cases(tmp_path, monkeypatch):

    # Use an isolated database containing fictional test data.
    test_db = tmp_path / "security_test.db"
    monkeypatch.setattr(database, "DB_PATH", test_db)

    database.initialize_database()

    assumptions = {
        "monthly_hours": 40,
        "hourly_rate": 125,
        "automation_percentage": 0.60,
        "implementation_cost": 12000,
        "annual_maintenance": 2000,
    }

    results = {
        "annual_hours_saved": 288,
        "annual_gross_value": 36000,
        "annual_net_value": 34000,
        "first_year_net_benefit": 22000,
        "payback_months": 4.24,
    }

    case_id = database.save_business_case(
        "Alice's Business Case",
        "Fictional financial analysis",
        assumptions,
        results,
        owner_id="alice",
    )

    # Alice can retrieve her own record.
    alice_record = database.get_business_case(
        case_id,
        owner_id="alice",
    )

    assert alice_record is not None
    assert alice_record["title"] == "Alice's Business Case"

    # Bob cannot retrieve Alice's record.
    bob_record = database.get_business_case(
        case_id,
        owner_id="bob",
    )

    assert bob_record is None