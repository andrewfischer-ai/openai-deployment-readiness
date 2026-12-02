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