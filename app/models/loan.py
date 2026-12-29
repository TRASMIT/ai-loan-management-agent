from pydantic import BaseModel, Field
from typing import Optional
from typing import Literal
class LoanApplication(BaseModel):
    customer_id: str
    name: str
    age: int = Field(ge=18, le=100)
    monthly_income: float = Field(gt=0)
    monthly_expenses: float = Field(ge=0)
    existing_emi: float = Field(ge=0)
    loan_amount: float = Field(gt=0)
    loan_tenure_months: float = Field(gt=0)
    annual_interest_rate: float = Field(ge=0)

class LoanApplicationUpdate(BaseModel):
    name: Optional[str] = None
    age: Optional[int] = Field(default=None,ge=18,le=100)
    monthly_income: Optional[float] = Field(default=None,gt=0)
    monthly_expenses: Optional[float] = Field(default=None, ge = 0)
    existing_emi: Optional[float] = Field(default=None,ge=0)
    loan_amount: Optional[float] = Field(default=None, gt=0)
    loan_tenure_months: Optional[int] = Field(default=None, gt=0)
    annual_interest_rate: Optional[float] = Field(default=None, ge =0)

class StatusUpdateRequest(BaseModel):
    new_status: Literal[
        "DOCUMENT_REVIEW",
        "ELIGIBILITY_REVIEW",
        "PENDING_HUMAN_REVIEW",
        "APPROVED",
        "REJECTED"
    ]
    changed_by: str = Field(min_length = 1)
    reason: str | None = None

class DocumentReviewUpdateRequest(BaseModel):
    review_status: Literal[
        "REVIEWED",
        "NEEDS_CORRECTION"
    ]

    reviewer_comment: str | None = Field(
        default=None,
        max_length=1000
    )
