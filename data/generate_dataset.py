import numpy as np
import pandas as pd

np.random.seed(42)

number_of_loans = 2000

monthly_income = np.random.randint(15000,150001, number_of_loans)
loan_amount = np.random.randint(50000, 1500001, number_of_loans)
loan_tenure_months = np.random.choice([12,24,36,48,60,72,84], number_of_loans)
existing_monthly_debt = np.random.randint(0,40001, number_of_loans)
employment_years = np.random.randint(0,31,number_of_loans)
previous_missed_payments = np.random.randint(0,8,number_of_loans)
previous_defaults = np.random.choice([0,1], number_of_loans, p=[0.9,0.1])

dti = existing_monthly_debt/monthly_income
risk_score = (2.0*dti
              + 0.12*previous_missed_payments
              +0.9*previous_defaults
              -0.025*employment_years
              +np.random.normal(0,0.5,number_of_loans))

defaulted = (risk_score > 0.9).astype(int)
data = pd.DataFrame({
    "monthly_income": monthly_income,
    "loan_amount": loan_amount,
    "loan_tenure_months": loan_tenure_months,
    "existing_monthly_debt": existing_monthly_debt,
    "employment_years": employment_years,
    "previous_missed_payments": previous_missed_payments,
    "previous_defaults": previous_defaults,
    "defaulted": defaulted 
})

data.to_csv(
    "data/loan_risk_dataset.csv",
    index=False
)

print("Dataset generated successfully!")
print(data.head())
print("\nDataset shape:", data.shape)
print("\nTarget distribution:")
print(data["defaulted"].value_counts())
