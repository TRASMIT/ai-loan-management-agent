from app.document_processing.information_extractor import(
    extract_loan_information
)

def text_extract_loan_information():
    text = """
LOAN APPLICATION

Application Name: Rahul Sharma
Age: 25
Monthly Income: Rs. 50,000
Monthly Expenses: Rs. 15,000
Exisitng EMI: Rs. 8,000
Loan Amount: Rs. 5,00,000
Loan Tenure: 60 months
Interest Rate: 10%
"""
    result = extract_loan_information(text)
    print("\nEXTRACTED INFORMATION:")
    print(result)

    assert result["applicant_name"] == "Rahul Sharma"
    assert result["age"] == 25
    assert result["monthly_income"]== 50000
    assert result["monthly_expenses"] == 15000
    assert result["existing_emi"] == 8000
    assert result["loan_amount"] == 500000
    assert result["loan_tenure_months"] == 60
    assert result["annual_interest_rate"] == 10

if __name__ == "__main__":
    text_extract_loan_information()
    print("\nAll extraction checks passed!")
