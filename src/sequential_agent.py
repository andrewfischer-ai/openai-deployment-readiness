import json

from dotenv import load_dotenv
from openai import OpenAI

from src.financial_tool_schema import financial_tool
from src.financial_tool_executor import execute_financial_tool

load_dotenv()

client = OpenAI()

question = """
Evaluate these two AI investments sequentially.

Investment A:
40 monthly hours, $125 hourly rate, 60% automation,
$12,000 implementation, $2,000 annual maintenance.

Investment B:
80 monthly hours, $100 hourly rate, 50% automation,
$30,000 implementation, $5,000 annual maintenance.

First calculate Investment A.
After receiving its results, calculate Investment B.
Then compare both and recommend which should receive
priority for first-year financial return.
"""

response = client.responses.create(
    model="gpt-6-luna",
    instructions=(
        "You are an executive AI investment analyst. "
        "Use the financial calculation tool for both investments. "
        "Calculate Investment A first. "
        "Wait for its tool result before requesting Investment B. "
        "Do not invent financial calculations. "
        "Distinguish labor-capacity value from cash savings."
    ),
    tools=[financial_tool],
    input=question,
)

total_tool_calls = 0
max_rounds = 5

for round_number in range(1, max_rounds + 1):

    print(f"\nAGENT ROUND {round_number}")

    tool_outputs = []

    for item in response.output:

        if item.type != "function_call":
            continue

        if item.name != "calculate_business_case":
            raise ValueError(f"Unknown tool: {item.name}")

        arguments = json.loads(item.arguments)

        result = execute_financial_tool(arguments)

        total_tool_calls += 1

        print(f"Executed tool call {total_tool_calls}")
        print(json.dumps(result, indent=2))

        tool_outputs.append({
            "type": "function_call_output",
            "call_id": item.call_id,
            "output": json.dumps(result),
        })

    if not tool_outputs:
        print("\nFINAL AGENT RESPONSE")
        print(response.output_text)
        print("\nTOTAL TOOL CALLS:", total_tool_calls)
        break

    response = client.responses.create(
        model="gpt-6-luna",
        previous_response_id=response.id,
        tools=[financial_tool],
        input=tool_outputs,
    )

else:
    raise RuntimeError("Agent exceeded maximum execution rounds.")