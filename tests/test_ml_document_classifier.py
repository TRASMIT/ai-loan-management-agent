from ml.predict_document import predict_document_type

def test_predict_salary_slip():
    text="""
Employee Salary Slip
Basic Salary
Gross Salary
Net Salary
Monthly Payroll
"""

    result = predict_document_type(text)
    assert result["document_type"] == "SALARY_SLIP"

def test_predict_bank_statement():
    text="""
Bank Account Statement
Opening Balance
Closing Balance
Transaction Details
Debit Credit
"""
    result = predict_document_type(text)
    assert result["document_type"] == "BANK_STATEMENT"
def test_empty_document():
    result = predict_document_type("")

    assert result["document_type"] == "UNKNOWN"
    assert result["confidence"] == 0.0
