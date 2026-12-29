
from typing import TypedDict, Any


class LoanAgentState(TypedDict):
    customer_id: str
    application: dict | None
    financial_assessment: dict | None
    uploaded_file: Any
    document_results: dict | None
    issues: list[str]
    human_review_required: bool
    final_summary: str | None
    ai_analysis: str | None
