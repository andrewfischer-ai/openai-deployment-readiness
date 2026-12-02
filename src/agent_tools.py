BUSINESS_CASE_TOOL = {
    "type": "function",
    "name": "calculate_business_case",
    "description": (
        "Calculate the financial benefits and payback period "
        "for a proposed AI automation investment."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "monthly_hours": {
                "type": "number",
                "description": "Hours spent monthly on the task."
            },
            "hourly_rate": {
                "type": "number",
                "description": "Fully loaded hourly labor rate in USD."
            },
            "automation_percentage": {
                "type": "number",
                "description": (
                    "Fraction of work automated, from 0 to 1. "
                    "For example, 60% is 0.60."
                )
            },
            "implementation_cost": {
                "type": "number",
                "description": "One-time implementation cost in USD."
            },
            "annual_maintenance": {
                "type": "number",
                "description": "Annual maintenance cost in USD."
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