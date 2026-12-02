from pydantic import ValidationError

from src.financial_engine import calculate_business_case
from src.financial_validation import FinancialInputs


def execute_financial_tool(arguments):

    try:
        validated = FinancialInputs(**arguments)

        results = calculate_business_case(
            **validated.model_dump()
        )

        return {
            "status": "success",
            "results": results
        }

    except ValidationError as error:

        return {
            "status": "validation_error",
            "message": "Invalid financial inputs.",
            "errors": [
                {
                    "field": ".".join(str(part) for part in item["loc"]),
                    "message": item["msg"]
                }
                for item in error.errors()
            ]
        }