from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

from src.authentication import authenticate_api_key, Identity
from src.financial_engine import calculate_business_case
from src.database import get_business_case
from src.investment_service import evaluate_investment

# Create the API application
app = FastAPI(
    title="AI Deployment Readiness API",
    version="1.0.0"
)
# Read the API key from the request header.
# Missing keys will be handled by our authentication function.
api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def get_current_identity(
    api_key: str | None = Security(api_key_header)
) -> Identity:
    """
    Establish the caller's identity using a server-trusted key.
    """
    return authenticate_api_key(api_key)

# Define the API input requirements
class BusinessCaseInput(BaseModel):
    monthly_hours: float = Field(ge=0)
    hourly_rate: float = Field(ge=0)
    automation_percentage: float = Field(ge=0, le=1)
    implementation_cost: float = Field(ge=0)
    annual_maintenance: float = Field(ge=0)

class InvestmentInput(BusinessCaseInput):
    investment_name: str = Field(min_length=1)
    description: str = Field(min_length=1)

# API health-check endpoint
@app.get("/")
def home():
    return {"status": "AI Deployment Readiness API is running"}


# Financial calculation endpoint
@app.post("/calculate")
def calculate(
    data: BusinessCaseInput,
    identity: Identity = Depends(get_current_identity)
):

    results = calculate_business_case(
        monthly_hours=data.monthly_hours,
        hourly_rate=data.hourly_rate,
        automation_percentage=data.automation_percentage,
        implementation_cost=data.implementation_cost,
        annual_maintenance=data.annual_maintenance
    )

    return results

# Retrieve a saved business case
@app.get("/business-cases/{business_case_id}")
def retrieve_business_case(
    business_case_id: int,
    identity: Identity = Depends(get_current_identity)
):

    record = get_business_case(
        business_case_id,
        identity.user_id
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Business case not found"
        )

    return record

@app.post("/evaluate-investment")
def evaluate(
    data: InvestmentInput,
    identity: Identity = Depends(get_current_identity)
):

    financial_inputs = data.model_dump(
        exclude={"investment_name", "description"}
    )

    result = evaluate_investment(
        investment_name=data.investment_name,
        description=data.description,
        financial_inputs=financial_inputs,
        identity=identity,
    )

    if result["status"] != "evaluation_complete":
        raise HTTPException(
            status_code=422,
            detail=result
        )

    return result