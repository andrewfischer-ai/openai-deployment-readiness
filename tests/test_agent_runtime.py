import json
from types import SimpleNamespace

from src.agent_runtime import execute_tool_calls


VALID_ARGUMENTS = {
    "monthly_hours": 40,
    "hourly_rate": 125,
    "automation_percentage": 0.6,
    "implementation_cost": 12000,
    "annual_maintenance": 2000,
}


def make_tool_call(arguments, call_id="call_1"):
    return SimpleNamespace(
        type="function_call",
        name="calculate_business_case",
        arguments=json.dumps(arguments),
        call_id=call_id,
    )


def test_valid_tool_call():

    call = make_tool_call(VALID_ARGUMENTS)

    outputs, errors = execute_tool_calls([call])

    assert len(outputs) == 1
    assert errors == []

    result = json.loads(outputs[0]["output"])

    assert result["status"] == "success"
    assert result["results"]["annual_hours_saved"] == 288


def test_multiple_tool_calls():

    call_a = make_tool_call(
        VALID_ARGUMENTS,
        call_id="call_a",
    )

    call_b = make_tool_call(
        {
            **VALID_ARGUMENTS,
            "monthly_hours": 80,
        },
        call_id="call_b",
    )

    outputs, errors = execute_tool_calls([call_a, call_b])

    assert len(outputs) == 2
    assert errors == []

    assert outputs[0]["call_id"] == "call_a"
    assert outputs[1]["call_id"] == "call_b"


def test_invalid_financial_inputs():

    invalid = {
        **VALID_ARGUMENTS,
        "automation_percentage": 1.5,
    }

    call = make_tool_call(invalid)

    outputs, errors = execute_tool_calls([call])

    result = json.loads(outputs[0]["output"])

    assert result["status"] == "validation_error"


def test_unknown_tool_is_blocked():

    call = SimpleNamespace(
        type="function_call",
        name="delete_database",
        arguments="{}",
        call_id="call_unknown",
    )

    outputs, errors = execute_tool_calls([call])

    assert outputs == []
    assert len(errors) == 1
    assert "Unknown tool" in errors[0]

def test_malformed_json_is_handled():

    call = SimpleNamespace(
        type="function_call",
        name="calculate_business_case",
        arguments="{invalid json",
        call_id="bad_json",
    )

    outputs, errors = execute_tool_calls([call])

    assert len(outputs) == 1
    assert len(errors) == 1

    result = json.loads(outputs[0]["output"])

    assert result["status"] == "execution_error"


def test_duplicate_tool_call_is_blocked():

    call_a = make_tool_call(
        VALID_ARGUMENTS,
        call_id="duplicate",
    )

    call_b = make_tool_call(
        VALID_ARGUMENTS,
        call_id="duplicate",
    )

    outputs, errors = execute_tool_calls([call_a, call_b])

    assert len(outputs) == 1
    assert len(errors) == 1
    assert "Duplicate tool call ID" in errors[0]


def test_tool_call_limit():

    calls = [
        make_tool_call(
            VALID_ARGUMENTS,
            call_id=f"call_{index}",
        )
        for index in range(7)
    ]

    outputs, errors = execute_tool_calls(calls)

    assert len(outputs) == 5
    assert "Maximum tool call limit exceeded" in errors