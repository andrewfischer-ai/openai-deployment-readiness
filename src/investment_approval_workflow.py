from src.financial_tool_executor import execute_financial_tool
from src.approval_gate import request_approval


def evaluate_investment(
    investment_name: str,
    financial_inputs: dict,
) -> dict:

    # Step 1: Calculate the financial business case.
    calculation = execute_financial_tool(financial_inputs)

    if calculation["status"] != "success":
        return {
            "investment": investment_name,
            "status": "calculation_failed",
            "details": calculation,
        }

    financial_results = calculation["results"]

    print("\nFINANCIAL EVALUATION")
    print(f"Investment: {investment_name}")
    print(
        f"First-year net benefit: "
        f"${financial_results['first_year_net_benefit']:,.2f}"
    )
    print(
        f"Payback: "
        f"{financial_results['payback_months']:.2f} months"
    )

    # Step 2: Human authorization is handled separately.
    approval = request_approval(
        investment_name=investment_name,
        implementation_cost=financial_inputs["implementation_cost"],
    )

    return {
        "investment": investment_name,
        "status": approval["status"],
        "financial_results": financial_results,
        "approval": approval,
    }

def can_proceed(workflow_result: dict) -> bool:
    """
    Allow a simulated next action only when the
    approval gate has explicitly permitted it.
    """

    approval = workflow_result.get("approval", {})

    return (
        workflow_result.get("status")
        in {"approved", "approval_not_required"}
        and approval.get("approved") is True
    )

if __name__ == "__main__":

    investment = {
        "monthly_hours": 80,
        "hourly_rate": 100,
        "automation_percentage": 0.5,
        "implementation_cost": 30000,
        "annual_maintenance": 5000,
    }

    result = evaluate_investment(
        investment_name="Investment B",
        financial_inputs=investment,
    )

    print("\nFINAL WORKFLOW RESULT")
    print(result)