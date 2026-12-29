def compare_values(
    field_name,
    application_value,
    document_value,
    tolerance=0
):
    """
    Compare a field from the application
    with the value extracted from a document.
    """

    if application_value is None or document_value is None:
        return {
            "field": field_name,
            "status": "MISSING_INFORMATION",
            "application_value": application_value,
            "document_value": document_value
        }

    difference = abs(application_value - document_value)

    if difference <= tolerance:
        status = "MATCH"
    else:
        status = "DISCREPANCY"

    return {
        "field": field_name,
        "status": status,
        "application_value": application_value,
        "document_value": document_value,
        "difference": difference
    }


def verify_loan_documents(application, salary_slip):
    """
    Compare application details with salary slip details.
    """

    results = []

    # Compare applicant names.
    application_name = application.get(
        "applicant_name",
        application.get("name")
    )
    document_name = salary_slip.get("applicant_name")

    if not application_name or not document_name:
        name_result = {
            "field": "name",
            "status": "MISSING_INFORMATION",
            "application_value": application_name,
            "document_value": document_name
        }
    else:
        name_result = {
            "field": "name",
            "status": (
                "MATCH"
                if application_name.strip().casefold()
                == document_name.strip().casefold()
                else "DISCREPANCY"
            ),
            "application_value": application_name,
            "document_value": document_name
        }

    results.append(name_result)

    # Compare monthly income.
    income_result = compare_values(
        field_name="monthly_income",
        application_value=application.get("monthly_income"),
        document_value=salary_slip.get("monthly_income"),
        tolerance=0
    )

    results.append(income_result)

    return {
        "total_checks": len(results),
        "matches": sum(
            result["status"] == "MATCH" for result in results
        ),
        "discrepancies": sum(
            result["status"] == "DISCREPANCY" for result in results
        ),
        "missing_information": sum(
            result["status"] == "MISSING_INFORMATION"
            for result in results
        ),
        "results": results,
        "requires_human_review": any(
            result["status"] != "MATCH" for result in results
        )
    }