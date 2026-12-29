from app.models.loan import LoanApplication

applicant = LoanApplication(
    customer_id="C001",
    name="Rahul",
    age=25,
    monthly_income=50000,
    monthly_expenses=15000,
    existing_emi=8000,
    loan_amount=500000,
    loan_tenure_months=60,
    annual_interest_rate=10
)
print(applicant)
print(applicant.model_dump())