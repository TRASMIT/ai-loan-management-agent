from app.document_processing.information_extractor import (
    extract_field,
    clean_amount
)


def extract_bank_statement_information(text):

    extracted_data = {

        "account_holder": extract_field(
            text,
            r"Account Holder:\s*([A-Za-z ]+)"
        ),

        "account_number": extract_field(
            text,
            r"Account Number:\s*(\d+)"
        ),

        "opening_balance": extract_field(
            text,
            r"Opening Balance:\s*(?:Rs\.?\s*)?([\d,]+)",
            clean_amount
        ),

        "closing_balance": extract_field(
            text,
            r"Closing Balance:\s*(?:Rs\.?\s*)?([\d,]+)",
            clean_amount
        )
    }

    return extracted_data