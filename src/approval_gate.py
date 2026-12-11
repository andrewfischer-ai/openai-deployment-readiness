def assess_approval_requirement(
    investment_name: str,
    implementation_cost: float,
    approval_threshold: float = 10000,
) -> dict:
    """
    Determine approval requirements without interactive input.
    """

    if implementation_cost <= approval_threshold:
        return {
            "investment": investment_name,
            "status": "approval_not_required",
            "approved": True,
        }

    return {
        "investment": investment_name,
        "status": "pending_approval",
        "approved": False,
    }
def request_approval(
    investment_name: str,
    implementation_cost: float,
    approval_threshold: float = 10000,
) -> dict:
    """
    Require human approval for investments above the threshold.
    """

    if implementation_cost <= approval_threshold:
        return {
            "investment": investment_name,
            "status": "approval_not_required",
            "approved": True,
        }

    print("\nHUMAN APPROVAL REQUIRED")
    print(f"Investment: {investment_name}")
    print(f"Implementation cost: ${implementation_cost:,.2f}")
    print(f"Approval threshold: ${approval_threshold:,.2f}")

    decision = input("Approve investment? (yes/no): ").strip().lower()

    if decision == "yes":
        return {
            "investment": investment_name,
            "status": "approved",
            "approved": True,
        }

    return {
        "investment": investment_name,
        "status": "rejected",
        "approved": False,
    }


if __name__ == "__main__":

    result = request_approval(
        investment_name="Investment B",
        implementation_cost=30000,
    )

    print("\nAPPROVAL RESULT")
    print(result)