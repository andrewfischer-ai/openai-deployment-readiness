from src.financial_tool_executor import execute_financial_tool
from src.approval_gate import assess_approval_requirement
from src.rag_assistant import answer_question
from src.database import initialize_database, save_business_case
from src.authentication import Identity


def evaluate_investment(
    investment_name: str,
    description: str,
    financial_inputs: dict,
    identity: Identity,
) -> dict:

    # Step 1: Calculate financial results
    calculation = execute_financial_tool(financial_inputs)

    if calculation["status"] != "success":
        return calculation

    financial_results = calculation["results"]

    # Step 2: Assess approval requirements
    approval = assess_approval_requirement(
        investment_name=investment_name,
        implementation_cost=financial_inputs["implementation_cost"],
    )

    # Step 3: Retrieve relevant policy guidance
    policy_question = (
        f"What policy and approval requirements apply "
        f"to an AI investment costing "
        f"${financial_inputs['implementation_cost']:,.2f}?"
    )

    policy_guidance = answer_question(
        question=policy_question,
        user_role=identity.role,
    )

    # Step 4: Save the financial business case
    initialize_database()

    business_case_id = save_business_case(
        title=investment_name,
        description=description,
        assumptions=financial_inputs,
        results=financial_results,
        owner_id=identity.user_id,
    )

    # Step 5: Return the consolidated evaluation
    return {
        "status": "evaluation_complete",
        "business_case_id": business_case_id,
        "investment_name": investment_name,
        "financial_results": financial_results,
        "policy_guidance": policy_guidance,
        "approval": approval,
    }