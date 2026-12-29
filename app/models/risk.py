
from pydantic import BaseModel, Field


class RiskPredictionRequest(BaseModel):
    customer_id: str = Field(min_length=1)

    monthly_income: float = Field(gt=0)
    loan_amount: float = Field(gt=0)
    loan_tenure_months: int = Field(gt=0)
    existing_monthly_debt: float = Field(ge=0)
    employment_years: int = Field(ge=0, le=60)
    previous_missed_payments: int = Field(ge=0)
    previous_defaults: int = Field(ge=0, le=1)
