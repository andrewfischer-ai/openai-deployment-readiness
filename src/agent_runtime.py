import json

from src.financial_tool_executor import execute_financial_tool


def execute_tool_calls(response_output):
    """
    Execute supported tool calls from an AI response.

    Returns:
        tool_outputs: Results to send back to GPT
        errors: Any execution errors
    """

    tool_outputs = []
    errors = []

    seen_call_ids = set()
    max_tool_calls = 5

    for item in response_output:

        if item.type != "function_call":
            continue

        if item.call_id in seen_call_ids:
            errors.append(f"Duplicate tool call ID: {item.call_id}")
            continue

        seen_call_ids.add(item.call_id)

        if len(seen_call_ids) > max_tool_calls:
            errors.append("Maximum tool call limit exceeded")
            break

        if item.name != "calculate_business_case":
            errors.append(f"Unknown tool: {item.name}")
            continue

        try:
            arguments = json.loads(item.arguments)
            result = execute_financial_tool(arguments)

        except (json.JSONDecodeError, TypeError, ValueError) as error:
            result = {
                "status": "execution_error",
                "message": str(error),
            }
            errors.append(str(error))

        tool_outputs.append({
            "type": "function_call_output",
            "call_id": item.call_id,
            "output": json.dumps(result),
        })

    return tool_outputs, errors