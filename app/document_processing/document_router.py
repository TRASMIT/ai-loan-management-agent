from ml.predict_document import predict_document_type

from app.document_processing.document_classifier import classify_document
from app.document_processing.salary_extractor import extract_salary_information
from app.document_processing.bank_statement_extractor import (
    extract_bank_statement_information
)


def route_document_extraction(text):

    # Step 1: Get ML prediction
    ml_result = predict_document_type(text)

    # Step 2: Get rule-based prediction
    rule_result = classify_document(text)

    ml_type = ml_result["document_type"]
    rule_type = rule_result["document_type"]

    # Step 3: Check whether predictions agree
    classifiers_disagree = ml_type != rule_type

    # Step 4: Accept a type only when both classifiers agree
    if (
        ml_type == rule_type
        and ml_type != "UNKNOWN"
    ):
        document_type = ml_type
    else:
        document_type = "UNKNOWN"

    # Step 5: Extract information based on the agreed type
    if document_type == "SALARY_SLIP":
        extracted_data = extract_salary_information(text)

    elif document_type == "BANK_STATEMENT":
        extracted_data = extract_bank_statement_information(text)

    else:
        extracted_data = {}

    # Step 6: Decide whether human review is required
    requires_human_review = (
        document_type == "UNKNOWN"
        or ml_result["confidence"] < 0.60
        or classifiers_disagree
        or not extracted_data
    )

    return {
        "classification": {
            "document_type": document_type,
            "ml_document_type": ml_type,
            "confidence": ml_result["confidence"],
            "rule_based_type": rule_type,
            "classifiers_disagree": classifiers_disagree
        },
        "extracted_data": extracted_data,
        "requires_human_review": requires_human_review
    }