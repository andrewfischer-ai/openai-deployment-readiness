from pydantic import BaseModel, Field


class FinancialInputs(BaseModel):
    monthly_hours: float = Field(ge=0)
    hourly_rate: float = Field(ge=0)
    automation_percentage: float = Field(ge=0, le=1)
    implementation_cost: float = Field(ge=0)
    annual_maintenance: float = Field(ge=0)