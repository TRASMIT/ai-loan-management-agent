from app.document_processing.document_router import route_document_extraction

def test_salary_slip_routing():
    text="""
SALARY_SLIP
Applicant: Rahul Sharma
Basic Salary: 40000
Gross Salary: 50000
Net Salary: 45000
Employer: ABC Technologies
"""

    result = route_document_extraction(text)
    assert result["classification"]["document_type"] == "SALARY_SLIP"
    assert result["extracted_data"]["gross_salary"] == 50000.0
    assert result["extracted_data"]["net_salary"] == 45000.0

def test_bank_statement_routing():
    text = """
BANK STATEMENT
Account Holder: Rahul Sharma
Account Number: 1234567890
Opening Balance: 10000
Closing Balance: 25000
"""
    result = route_document_extraction(text)
    assert result["classification"]["document_type"] == "BANK_STATEMENT"
    assert result["extracted_data"]["opening_balance"] == 10000.0
    assert result["extracted_data"]["closing_balance"] == 25000.0

def test_unknown_document_routing():
    text = "General information about a company."
    result = route_document_extraction(text)

    assert result["classification"]["document_type"] == "UNKNOWN"
    assert result["extracted_data"] == {}
    assert result["requires_human_review"] is True

def test_salary_document_is_classified():
    text="""
Employee Salary Slip
Applicant Name: Rahul
Basic Salary: 30000
Gross Salary: 40000
Net Salarry: 35000
Employer: ABC Technologies
"""
    result = route_document_extraction(text)
    assert result["classification"]["document_type"] == "SALARY_SLIP"
    assert "net_salary" in result["extracted_data"]

def test_bank_document_is_classified():
    text = """
Bank Account Statement
Account Holder: Rahul
Account Number: 123456789
Opening Balance: 10000
Closing Balance: 25000
Transaction Details
"""
    result = route_document_extraction(text)
    assert result["classification"]["document_type"] == "BANK_STATEMENT"
    assert "closing_balance" in result["extracted_data"]

def test_empty_document_requires_review():
    result = route_document_extraction("")
    assert result["classification"]["document_type"] == "UNKNOWN"
    assert result["requires_human_review"] is True
    