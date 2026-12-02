import json

from dotenv import load_dotenv
from openai import OpenAI
from src.financial_tool_executor import execute_financial_tool

load_dotenv()

client = OpenAI()


financial_tool = {
    "type": "function",
    "name": "calculate_business_case",
    "description": (
        "Calculate the financial value, costs, and payback "
        "period of an AI automation investment."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "monthly_hours": {
                "type": "number",
                "description": "Monthly labor hours before automation."
            },
            "hourly_rate": {
                "type": "number",
                "description": "Fully loaded hourly labor rate in dollars."
            },
            "automation_percentage": {
                "type": "number",
                "description": "Fraction of work automated, from 0 to 1."
            },
            "implementation_cost": {
                "type": "number",
                "description": "One-time implementation cost in dollars."
            },
            "annual_maintenance": {
                "type": "number",
                "description": "Annual maintenance cost in dollars."
            }
        },
        "required": [
            "monthly_hours",
            "hourly_rate",
            "automation_percentage",
            "implementation_cost",
            "annual_maintenance"
        ],
        "additionalProperties": False
    },
    "strict": True
}


question = (
    "Evaluate an AI automation investment involving "
    "40 monthly labor hours at $125 per hour, "
    "60% automation, $12,000 implementation cost, "
    "and $2,000 annual maintenance."
)


response = client.responses.create(
    model="gpt-6-luna",
    instructions=(
        "You are an AI investment analysis assistant. "
        "Use the financial calculation tool for quantitative "
        "investment evaluations. "
        "Before requesting a calculation, verify that all "
        "five required inputs are available: monthly_hours, "
        "hourly_rate, automation_percentage, "
        "implementation_cost, and annual_maintenance. "
        "If any required information is missing, ask the "
        "user for those inputs instead of inventing values. "
        "Never assume missing financial information is zero."
    ),
    tools=[financial_tool],
    tool_choice="auto",
    input=question
)

tool_called = False

for item in response.output:

    if item.type == "function_call":
        tool_called = True

        print("\nTOOL REQUESTED:")
        print(item.name)

        print("\nARGUMENTS:")
        print(json.dumps(json.loads(item.arguments), indent=4))

        # Convert GPT's JSON arguments to Python values
        arguments = json.loads(item.arguments)

        # Verify the requested function is permitted
        if item.name != "calculate_business_case":
            raise ValueError(f"Unknown tool: {item.name}")

        # Validate inputs and execute the financial engine
        results = execute_financial_tool(arguments)

        print("\nTOOL EXECUTION RESULTS:")
        print(json.dumps(results, indent=4))

        # Return the calculated results to GPT
        tool_output = {
            "type": "function_call_output",
            "call_id": item.call_id,
            "output": json.dumps(results)
        }

        final_response = client.responses.create(
            model="gpt-6-luna",
            previous_response_id=response.id,
            instructions=(
                "You are an executive AI investment analyst. "
                "Use only the financial results provided by the tool. "
                "Explain the annual value, first-year benefit, "
                "and payback period. "
                "Distinguish labor-capacity value from actual cash savings. "
                "Keep the assessment concise."
            ),
            input=[tool_output],
            tool_choice="none"
        )

        print("\nEXECUTIVE INVESTMENT ASSESSMENT:")
        print(final_response.output_text)

if not tool_called:
    print("\nDIRECT MODEL RESPONSE:")
    print(response.output_text)