import json

from dotenv import load_dotenv
from openai import OpenAI

from src.financial_tool_schema import financial_tool
from src.financial_tool_executor import execute_financial_tool


load_dotenv()

client = OpenAI()


question = """
Compare these two fictional AI automation investments.

Investment A:
- Monthly labor hours: 40
- Hourly rate: $125
- Automation percentage: 60%
- Implementation cost: $12,000
- Annual maintenance: $2,000

Investment B:
- Monthly labor hours: 80
- Hourly rate: $100
- Automation percentage: 50%
- Implementation cost: $30,000
- Annual maintenance: $5,000

Use the financial calculation tool separately for each
investment. Compare the financial results and recommend
which investment should receive priority.
"""


response = client.responses.create(
    model="gpt-6-luna",
    instructions=(
        "You are an AI investment analyst. "
        "Calculate each investment using the financial tool. "
        "Do not invent financial results. "
        "Base your comparison on the tool outputs."
    ),
    tools=[financial_tool],
    tool_choice="required",
    input=question
)

expected_investments = {
    "A": {
        "monthly_hours": 40,
        "hourly_rate": 125,
        "automation_percentage": 0.6,
        "implementation_cost": 12000,
        "annual_maintenance": 2000
    },
    "B": {
        "monthly_hours": 80,
        "hourly_rate": 100,
        "automation_percentage": 0.5,
        "implementation_cost": 30000,
        "annual_maintenance": 5000
    }
}

verified_investments = set()

tool_outputs = []

for item in response.output:

    if item.type == "function_call":

        print("\nTOOL REQUESTED:")
        print(item.name)

        if item.name != "calculate_business_case":
            raise ValueError(f"Unknown tool: {item.name}")

        arguments = json.loads(item.arguments)

        # Identify which investment the tool call represents
        investment_id = None

        for name, expected in expected_investments.items():
            if arguments == expected:
                investment_id = name
                break

        if investment_id is None:
            raise ValueError(
                "Tool arguments do not match an expected investment."
            )

        if investment_id in verified_investments:
            raise ValueError(
                f"Duplicate calculation for Investment {investment_id}"
            )

        verified_investments.add(investment_id)

        print(f"\nVERIFIED INVESTMENT: {investment_id}")

        print("\nARGUMENTS:")
        print(json.dumps(arguments, indent=4))

        results = execute_financial_tool(arguments)

        print("\nRESULTS:")
        print(json.dumps(results, indent=4))

        tool_outputs.append({
            "type": "function_call_output",
            "call_id": item.call_id,
            "output": json.dumps(results)
        })


print("\nTOTAL TOOL CALLS:", len(tool_outputs))

print("\nDEBUGGING VERIFICATION")
print("Verified investments:", verified_investments)
print("Expected investments:", {"A", "B"})
print("Sets match:", verified_investments == {"A", "B"})
print("Tool output count:", len(tool_outputs))

if verified_investments != {"A", "B"}:
    print("\nExpected both investments. Comparison not performed.")

else:
    final_response = client.responses.create(
        model="gpt-6-luna",
        previous_response_id=response.id,
        instructions=(
            "You are an executive AI investment analyst. "
            "Compare the two investments using only the "
            "financial results returned by the tools. "
            "Explain annual net value, first-year net benefit, "
            "and payback period. "
            "Recommend which investment should receive priority "
            "under a first-year return objective. "
            "Explain when the other investment might be preferable. "
            "Distinguish labor-capacity value from actual cash savings. "
            "Do not invent financial assumptions or results."
        ),
        input=tool_outputs,
        tool_choice="none"
    )

    print("\nEXECUTIVE INVESTMENT COMPARISON")
    print("-------------------------------")
    print(final_response.output_text)
