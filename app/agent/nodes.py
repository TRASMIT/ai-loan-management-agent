
from app.database.db import get_application_by_customer_id

from app.services.loan_service import assess_application_service

from app.services.document_service import (
    analyze_document_for_application
)

from app.agent.llm_client import generate_llm_response

import json 

def retrieve_application_node(state):
    customer_id = state["customer_id"]

    try:
        application = get_application_by_customer_id(customer_id)

        if application is None:
            return {
                "application": None,
                "issues": [
                    *state.get("issues", []),
                    "Loan application not found."
                ],
                "human_review_required": True
            }

        return {
            "application": application
        }

    except Exception as error:
        return {
            "application": None,
            "issues": [
                *state.get("issues", []),
                f"Application retrieval failed: {str(error)}"
            ],
            "human_review_required": True
        }


def financial_assessment_node(state):
    customer_id = state["customer_id"]

    try:
        assessment = assess_application_service(customer_id)

        return {
            "financial_assessment": assessment,
            "human_review_required": True
        }

    except Exception as error:
        return {
            "financial_assessment": None,
            "issues": [
                *state.get("issues", []),
                f"Financial assessment failed: {str(error)}"
            ],
            "human_review_required": True
        }


async def document_analysis_node(state):
    uploaded_file = state.get("uploaded_file")
    application = state.get("application")

    # No document was supplied.
    if uploaded_file is None:
        return {
            "document_results": None
        }

    if application is None:
        return {
            "document_results": None,
            "issues": [
                *state.get("issues", []),
                "Document analysis skipped because the application was not found."
            ],
            "human_review_required": True
        }

    try:
        result = await analyze_document_for_application(
            uploaded_file=uploaded_file,
            application=application
        )

        issues = list(state.get("issues", []))

        if result.get("missing_fields"):
            issues.append(
                "Document contains missing fields: "
                + ", ".join(result["missing_fields"])
            )

        if result.get("requires_human_review"):
            issues.append(
                "Document analysis indicates that human review is required."
            )

        discrepancy_report = result.get("discrepancy_report", {})

        if discrepancy_report.get("status") == "DISCREPANCY":
            issues.append(
                "A discrepancy was detected between the application "
                "and the submitted document."
            )

        return {
            "document_results": result,
            "issues": issues,
            "human_review_required": (
                True if result.get("requires_human_review")
                else state.get("human_review_required", True)
            )
        }

    except Exception as error:
        return {
            "document_results": None,
            "issues": [
                *state.get("issues", []),
                f"Document analysis failed: {str(error)}"
            ],
            "human_review_required": True
        }


def prepare_summary_node(state):
    ai_analysis = state.get("ai_analysis")
    application = state.get("application")
    assessment = state.get("financial_assessment")
    document_results = state.get("document_results")

    if application is None:
        return {
            "final_summary": "Application not found.",
            "human_review_required": True
        }

    summary = f"""
LOAN APPLICATION SUMMARY

Customer ID:
{state['customer_id']}

APPLICATION DETAILS:
{application}

FINANCIAL ASSESSMENT:
{assessment}

DOCUMENT ANALYSIS:
{document_results if document_results else "No document was supplied."}

ISSUES:
{state.get('issues', [])}

STATUS:
Requires loan officer review.

AI-GENERATED ANALYSIS:
{ai_analysis if ai_analysis else "AI analysis unavailable."}
"""


    return {
        "final_summary": summary,
        "human_review_required": True
    }


def application_not_found_node(state):
    return {
        "final_summary": (
            f"Application {state['customer_id']} "
            "was not found. No further analysis was performed."
        ),
        "human_review_required": True
    }


def detect_synthetic_document(document_results):

    pages = document_results.get("pages", [])

    document_text = " ".join(
        page.get("text", "")
        for page in pages
    ).lower()

    indicators = [
        "sample only",
        "synthetic sample",
        "for software testing",
        "demonstration document",
        "not valid for financial",
        "not valid for employment verification"
    ]

    detected_indicators = [
        indicator
        for indicator in indicators
        if indicator in document_text
    ]

    return {
        "is_synthetic_or_demo": bool(detected_indicators),
        "detected_indicators": detected_indicators
    }


def ai_analysis_node(state):

    application = state.get("application") or {}
    assessment = state.get("financial_assessment") or {}
    document_results = state.get("document_results") or {}
    synthetic_document_check = detect_synthetic_document(
        document_results
    )
    issues = state.get("issues", [])

    # ------------------------------------------
    # 1. Extract application information
    # ------------------------------------------

    application_summary = {
        "customer_id": application.get("customer_id"),
        "customer_name": application.get("name"),
        "age": application.get("age"),
        "monthly_income": application.get("monthly_income"),
        "monthly_expenses": application.get("monthly_expenses"),
        "existing_emi": application.get("existing_emi"),
        "loan_amount_requested": application.get("loan_amount"),
        "loan_tenure_months": application.get("loan_tenure_months"),
        "annual_interest_rate": application.get("annual_interest_rate"),
        "application_status": application.get("application_status")
    }

    # ------------------------------------------
    # 2. Extract financial assessment
    # ------------------------------------------

    affordability = assessment.get("affordability", {})

    financial_summary = {
        "assessment_status": assessment.get("assessment_status"),
        "initial_checks_passed": assessment.get("initial_checks_passed"),
        "disposable_income": affordability.get("disposable_income"),
        "proposed_emi": affordability.get("proposed_emi"),
        "total_monthly_debt": affordability.get("total_monthly_debt"),
        "dti": affordability.get("dti"),
        "assessment_issues": assessment.get("issues", [])
    }

    # ------------------------------------------
    # 3. Extract document information
    # ------------------------------------------

    extracted_data = document_results.get(
        "extracted_data",
        {}
    )

    discrepancy_report = document_results.get(
        "discrepancy_report",
        {}
    )

    document_summary = {
        "file_name": document_results.get("file_name"),
        "document_type": document_results.get(
            "classification", {}
        ).get("document_type"),
        "extracted_data": extracted_data,
        "missing_fields": document_results.get("missing_fields", []),
        "validation": document_results.get("validation", {}),
        "discrepancy_report": discrepancy_report,
        "requires_human_review": document_results.get(
            "requires_human_review",
            True
        ),
        "synthetic_document_check": synthetic_document_check
    }

    # ------------------------------------------
    # 4. Convert dictionaries to readable JSON
    # ------------------------------------------

    application_json = json.dumps(
        application_summary,
        indent=2,
        ensure_ascii=False
    )

    financial_json = json.dumps(
        financial_summary,
        indent=2,
        ensure_ascii=False
    )

    document_json = json.dumps(
        document_summary,
        indent=2,
        ensure_ascii=False
    )

    issues_json = json.dumps(
        issues,
        indent=2,
        ensure_ascii=False
    )

    # ------------------------------------------
    # 5. Construct the Gemini prompt
    # ------------------------------------------

    prompt = f"""
You are an AI assistant supporting a human loan officer
in an Indian loan management system.

Your job is to analyse the supplied information accurately
and produce a concise, structured report.

IMPORTANT RULES:

1. The APPLICATION DATA is the source of truth for
   information about the loan application.

2. Read every field in APPLICATION DATA before writing
   the report.

3. Never claim that loan amount, loan tenure, interest rate,
   income, expenses, or other application details are missing
   if they are present in APPLICATION DATA.

4. Distinguish between:
   - Information missing from the loan application.
   - Information missing from the submitted document.
   - Information that was not checked.

5. Do not assume that information absent from a salary slip
   is absent from the loan application.

6. Do not invent credit scores, employment history,
   repayment history, bank details, or KYC verification.

7. Treat extracted document information as evidence that
   requires appropriate verification. Successful text extraction
   does not establish document authenticity.

8. If a document identifies itself as synthetic, sample,
   demonstration, or invalid for verification, explicitly
   mention this and require human verification.

9. Explain discrepancies using the supplied discrepancy report.
   Do not invent discrepancies.

10. Explain financial calculations using the supplied
    financial assessment. Do not recalculate or invent values.

11. Never approve or reject a loan.

12. Always state that the final lending decision belongs
    to an authorised human loan officer.

13. The SYNTHETIC DOCUMENT CHECK is generated by deterministic
Python code. Treat its result as authoritative for detecting
the listed synthetic/demo indicators. If is_synthetic_or_demo
is true, explicitly state that the document is not suitable
for real financial or employment verification.

APPLICATION DATA:
{application_json}

FINANCIAL ASSESSMENT:
{financial_json}

DOCUMENT ANALYSIS:
{document_json}

PROCESSING ISSUES:
{issues_json}

GENERATE YOUR REPORT USING THIS STRUCTURE:

1. APPLICATION DETAILS
   - Customer ID and name
   - Monthly income
   - Monthly expenses
   - Existing EMI
   - Requested loan amount
   - Loan tenure
   - Annual interest rate
   - Application status

2. FINANCIAL ASSESSMENT
   - Disposable income
   - Proposed EMI
   - Total monthly debt
   - DTI ratio
   - Preliminary assessment result

3. DOCUMENT VERIFICATION
   - Document type
   - Extracted information
   - Validation results
   - Application-document comparison
   - Document authenticity limitations

4. MISSING INFORMATION
   - List only information genuinely absent from
     the relevant supplied data.
   - Clearly distinguish application information
     from document information.
   - If nothing is missing from the supplied application,
     say so.

5. POTENTIAL CONCERNS
   - Identify discrepancies, validation warnings,
     synthetic-document indicators and processing issues.
   - Do not invent concerns.

6. RECOMMENDED HUMAN REVIEW ACTIONS
   - Explain what the loan officer should verify.
   - Mention any additional documents that may be needed.
   - Do not make the final lending decision.

Keep the report factual, concise and professional.
"""

    # ------------------------------------------
    # 6. Generate Gemini analysis
    # ------------------------------------------

    try:

        ai_response = generate_llm_response(prompt)

        return {
            "ai_analysis": ai_response,
            "human_review_required": True
        }

    except Exception as error:

        return {
            "ai_analysis": (
                "AI analysis could not be generated. "
                "Manual loan officer review is required."
            ),
            "issues": [
                *issues,
                f"AI analysis failed: {str(error)}"
            ],
            "human_review_required": True
        }
