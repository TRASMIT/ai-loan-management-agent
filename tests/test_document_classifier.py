from app.document_processing.document_classifier import (
    classify_document
)

def test_salary_slip_classification():
    text= """
SALARY SLIP
Basic Salary: 40000
Gross Salary: 50000
Net Salary: 45000
"""
    result = classify_document(text)
    assert result["document_type"] == "SALARY_SLIP"
    assert result["confidence"] > 0

def test_bank_statement_classification():
    text = """
BANK STATEMENT
Opening Balance
Transaction Details
Closing Balance
"""
    result = classify_document(text)
    assert result["document_type"] == "BANK_STATEMENT"

def test_unknowm_document():
    text = "This document contains general information."
    result = classify_document(text)
    assert result["document_type"] == "UNKNOWN"
    assert result["confidence"] == 0

def test_empty_document():
    result = classify_document("")
    assert result["document_type"] == "UNKNOWN"