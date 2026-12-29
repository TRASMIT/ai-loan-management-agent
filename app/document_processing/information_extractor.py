import re
from pydantic import ValidationError
from app.models.loan import LoanApplication

def extract_field(text, pattern, conversion=str):

    match = re.search(pattern, text, re.IGNORECASE)

    if not match:
        return None

    value = match.group(1).strip()

    try:
        return conversion(value)
    except (ValueError, TypeError):
        return None

def clean_amount(value):
    value = value.strip()

    value = value.replace(",", "")
    value = value.replace("₹", "")

    value = re.sub(r"(?i)Rs\.?", "", value)

    return float(value.strip())

def extract_loan_information(text):
    applicant_name = extract_field(
        text,
        r"(?:Applicant\s*)?Name:\s*([^\n\r]+)",
        str
    )

    age = extract_field(
        text,
        r"Age:\s*(\d+)",
        int
    )
    monthly_income = extract_field(
        text,
        r"Monthly Income:\s*(?:Rs\.?\s*)?([\d,]+)",
        clean_amount
    )

    monthly_expenses = extract_field(
        text,
        r"Monthly Expenses:\s*(?:Rs\.?\s*)?([\d,]+)",
        clean_amount
    )

    existing_emi = extract_field(
        text,
        r"(?:Existing|Current|Monthly)?\s*EMIs?:\s*(?:Rs\.?\s*)?([\d,]+)",
        clean_amount
    )

    loan_amount = extract_field(
        text,
        r"Loan Amount:\s*(?:Rs\.?\s*)?([\d,]+)",
        clean_amount
    )

    loan_tenure = extract_field(
        text,
        r"Loan Tenure:\s*(\d+)\s*months?",
        int
    )

    interest_rate = extract_field(
        text,
        r"Interest Rate:\s*([\d.]+)\s*%?",
        float
    )

    return{
        "applicant_name":applicant_name,
        "age":age,
        "monthly_income":monthly_income,
        "monthly_expenses":monthly_expenses,
        "existing_emi":existing_emi,
        "loan_amount":loan_amount,
        "loan_tenure_months":loan_tenure,
        "annual_interest_rate":interest_rate
    }

def identify_missing_fields(extracted_data):
    required_fields = [
       "applicant_name",
       "age",
       "monthly_income",
       "monthly_expenses",
       "existing_emi",
       "loan_amount",
       "loan_tenure_months",
       "annual_interest_rate"
    ]

    missing_fields = []
    for field in required_fields:
        if extracted_data.get(field) is None:
            missing_fields.append(field)
    return missing_fields

def validate_extracted_application(extracted_data, customer_id):
    application_data = {
        "customer_id": customer_id,
        "name": extracted_data.get("applicant_name"),
        "age": extracted_data.get("age"),
        "monthly_income": extracted_data.get("monthly_income"),
        "monthly_expenses": extracted_data.get("monthly_expenses"),
        "existing_emi": extracted_data.get("existing_emi"),
        "loan_amount": extracted_data.get("loan_amount"),
        "loan_tenure_months": extracted_data.get("loan_tenure_months"),
        "annual_interest_rate": extracted_data.get("annual_interest_rate")

    }

    try:
        application = LoanApplication(**application_data)
        return{
            "valid": True,
            "data": application.model_dump(),
            "errors": []
        }
    except ValidationError as error:
        return{
            "valid": False,
            "data": None,
            "errors": error.errors()
        }

def validate_extracted_field(
    value,
    field_name,
    confidence=None
):

    # Case 1: Field is missing
    if value is None or str(value).strip() == "":
        return {
            "status": "MISSING",
            "value": None,
            "message": f"{field_name} was not extracted."
        }

    # Case 2: Confidence is low
    if confidence is not None and confidence < 60:
        return {
            "status": "UNCERTAIN",
            "value": value,
            "message": (
                f"{field_name} has low OCR confidence."
            )
        }

    # Case 3: Validate monetary values
    if "salary" in field_name.lower() or "income" in field_name.lower():

        try:
            numeric_value = float(value)

            if numeric_value <= 0:
                return {
                    "status": "INVALID",
                    "value": value,
                    "message": (
                        f"{field_name} must be greater than zero."
                    )
                }

        except (ValueError, TypeError):
            return {
                "status": "INVALID",
                "value": value,
                "message": (
                    f"{field_name} is not a valid number."
                )
            }

    # Case 4: Successfully validated
    return {
        "status": "VALID",
        "value": value,
        "message": f"{field_name} passed validation."
    }

def validate_salary_fields(extracted_data, confidence_data=None):

    if not isinstance(extracted_data, dict):
        extracted_data = {}

    if not isinstance(confidence_data, dict):
        confidence_data = {}

    fields_to_validate = [
        "applicant_name",
        "net_salary",
        "employer"
    ]

    results = {}

    for field in fields_to_validate:

        value = extracted_data.get(field)

        confidence = confidence_data.get(field)

        results[field] = validate_extracted_field(
            value=value,
            field_name=field,
            confidence=confidence
        )

    requires_human_review = any(
        result["status"] != "VALID"
        for result in results.values()
    )

    return {
        "fields": results,
        "requires_human_review": requires_human_review
    }