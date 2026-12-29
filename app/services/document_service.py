
from pathlib import Path
from tempfile import NamedTemporaryFile

from app.document_processing.ocr import process_pdf

from app.document_processing.discrepancy_detector import (
    verify_loan_documents
)

from app.document_processing.document_router import (
    route_document_extraction
)

from app.document_processing.salary_extractor import (
    prepare_salary_data_for_comparison,
    validate_salary_information
)

from app.database.db import save_document_review_db

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


async def analyze_loan_document(uploaded_file, customer_id):

    # Step 1: Validate file extension
    if Path(uploaded_file.filename or "").suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    # Step 2: Read file with size limit
    file_content = await uploaded_file.read(MAX_FILE_SIZE + 1)

    if len(file_content) > MAX_FILE_SIZE:
        raise ValueError("PDF must not exceed 10 MB.")

    if not file_content:
        raise ValueError("Uploaded file is empty.")

    # Step 3: Basic PDF signature check
    if not file_content.startswith(b"%PDF-"):
        raise ValueError("The uploaded file is not a valid PDF.")

    temporary_path = None

    try:
        # Step 4: Save temporarily
        with NamedTemporaryFile(
            suffix=".pdf",
            delete=False
        ) as temporary_file:

            temporary_file.write(file_content)
            temporary_path = Path(temporary_file.name)

        # Step 5: Extract text from PDF
        document_result = process_pdf(temporary_path)

        document_text = document_result["extracted_text"]

        # Step 6: Classify and route the document
        routing_result = route_document_extraction(document_text)

        classification = routing_result["classification"]
        document_type = classification["document_type"]

        # Step 7: Perform document-specific extraction
        extracted_data = routing_result["extracted_data"]

        if document_type == "SALARY_SLIP":

            missing_fields = [
                field
                for field in ["applicant_name", "net_salary"]
                if extracted_data.get(field) is None
            ]

            salary_validation = validate_salary_information(extracted_data)

            validation_result = salary_validation

            validation_requires_review = (
                salary_validation["requires_human_review"]
            )

        elif document_type == "BANK_STATEMENT":

            missing_fields = [
                field
                for field in [
                    "account_holder",
                    "opening_balance",
                    "closing_balance"
                ]
                if extracted_data.get(field) is None
            ]

            validation_result = {
                "valid": None,
                "message": (
                    "Bank statement extraction completed. "
                    "Bank-specific validation is not implemented yet."
                )
            }

            validation_requires_review = True

        else:

            missing_fields = []

            validation_result = {
                "valid": None,
                "message": (
                    "This document type is not yet supported "
                    "by a dedicated extraction and validation process."
                )
            }

            validation_requires_review = True

        # Step 8: Determine whether human review is required
        requires_human_review = (
            bool(missing_fields)
            or validation_requires_review
            or routing_result["requires_human_review"]
        )

        # Step 9: Return analysis results
        return {
            "file_name": uploaded_file.filename,
            "customer_id": customer_id,
            "total_pages": document_result["total_pages"],
            "pages": document_result["pages"],
            "extracted_data": extracted_data,
            "missing_fields": missing_fields,
            "validation": validation_result,
            "classification": classification,
            "document_specific_data": extracted_data,
            "requires_human_review": requires_human_review,
            "salary_validation": (
                salary_validation
                if document_type == "SALARY_SLIP"
                else None
            )
        }

    finally:
        # Step 10: Delete temporary file
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()


async def analyze_document_for_application(
    uploaded_file,
    application
):

    # Step 1: Analyze the uploaded document
    result = await analyze_loan_document(
        uploaded_file=uploaded_file,
        customer_id=application["customer_id"]
    )

    # Step 2: Compare only salary slips with application data
    if result["classification"]["document_type"] == "SALARY_SLIP":

        salary_comparison_data = prepare_salary_data_for_comparison(
            result["extracted_data"]
        )

        # Compare the declared income with extracted net salary
        monthly_income = application.get(
            "monthly_income",
            application.get("income")
        )

        if monthly_income is None:
            discrepancy_report = {
                "status": "MISSING_INFORMATION",
                "message": (
                    "Monthly income is missing from the loan application. "
                    "Salary comparison could not be completed."
                ),
                "requires_human_review": True
            }
        else:
            discrepancy_report = verify_loan_documents(
                application={
                    "applicant_name": application["name"],
                    "monthly_income": monthly_income
                },
                salary_slip=salary_comparison_data
            )

        result["salary_comparison"] = salary_comparison_data
        result["discrepancy_report"] = discrepancy_report

        result["requires_human_review"] = (
            result["requires_human_review"]
            or discrepancy_report["requires_human_review"]
        )

    else:

        result["discrepancy_report"] = {
            "status": "NOT_APPLICABLE",
            "message": (
                "Application comparison is currently implemented "
                "only for salary slips."
            ),
            "requires_human_review": True
        }

        result["requires_human_review"] = True

        # Step 3: Save the completed analysis in SQLite
    review_id = save_document_review_db(
        customer_id=application["customer_id"],
        file_name=result["file_name"],
        document_type=result["classification"]["document_type"],
        extracted_data=result["extracted_data"],
        validation_data=result.get("salary_validation"),
        discrepancy_data=result.get("discrepancy_report")
    )

    # Step 4: Include the database review ID in the API response
    result["review_id"] = review_id

    return result
