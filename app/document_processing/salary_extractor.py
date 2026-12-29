
import re

from app.document_processing.information_extractor import (
    extract_field,
    clean_amount
)


def extract_salary_information(text):

    # Applicant name: supports Applicant Name and Employee Name.
    applicant_name = extract_field(
        text,
        r"(?:Applicant\s+Name|Employee\s+Name)\s*:?\s*\n?\s*([A-Za-z][A-Za-z ]*)"
    )
    # Salary amounts: supports values on the same line or next line.
    basic_salary = extract_field(
        text,
        r"Basic Salary\s*:?\s*(?:\n\s*)?(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)",
        clean_amount
    )

    gross_salary = extract_field(
        text,
        r"Gross Salary\s*:?\s*(?:\n\s*)?(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)",
        clean_amount
    )

    net_salary = extract_field(
        text,
        r"Net Salary\s*:?\s*(?:\n\s*)?(?:₹|Rs\.?\s*)?([\d,]+(?:\.\d+)?)",
        clean_amount
    )

    employer = extract_field(
        text,
        r"Employer\s*:?\s*([A-Za-z0-9 &.,-]+)"
    )

    return {
        "applicant_name": applicant_name,
        "basic_salary": basic_salary,
        "gross_salary": gross_salary,
        "net_salary": net_salary,
        "employer": employer
    }


def prepare_salary_data_for_comparison(extracted_data):
    """
    Prepare extracted salary information for comparison
    with a loan application's declared monthly income.
    """

    net_salary = extracted_data.get("net_salary")

    return {
        "applicant_name": extracted_data.get("applicant_name"),
        "monthly_income": net_salary,
        "income_source_field": "net_salary",
        "income_comparison_available": net_salary is not None
    }


def validate_salary_information(extracted_data):
    """
    Check whether extracted salary information
    is sufficiently complete for application comparison.
    """

    errors = []
    warnings = []

    applicant_name = extracted_data.get("applicant_name")
    net_salary = extracted_data.get("net_salary")
    gross_salary = extracted_data.get("gross_salary")
    basic_salary = extracted_data.get("basic_salary")

    if not applicant_name:
        errors.append("Applicant name is missing.")

    if net_salary is None:
        errors.append("Net salary is missing.")
    elif net_salary <= 0:
        errors.append("Net salary must be greater than zero.")

    if gross_salary is None:
        warnings.append("Gross salary is missing.")
    elif gross_salary <= 0:
        errors.append("Gross salary must be greater than zero.")

    if basic_salary is None:
        warnings.append("Basic salary is missing.")
    elif basic_salary <= 0:
        errors.append("Basic salary must be greater than zero.")

    if (
        gross_salary is not None
        and net_salary is not None
        and gross_salary < net_salary
    ):
        errors.append(
            "Gross salary is lower than net salary. "
            "Please verify the extracted values."
        )

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "requires_human_review": bool(errors or warnings)
    }
