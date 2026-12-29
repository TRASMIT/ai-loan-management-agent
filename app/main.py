import math

from app.database.db import (create_table, 
                             insert_application, 
                             get_all_applications,
                             get_application_by_customer_id,
                             delete_application,
                             update_application,
                             )

def validate_application(applicant):

    required_fields = [
    "customer_id",
    "name",
    "age",
    "monthly_income",
    "monthly_expenses",
    "existing_emi",
    "loan_amount",
    "loan_tenure_months",
    "annual_interest_rate"
]

    # Step 1: Check missing fields

    # Step 2: Check empty values
    for field in required_fields:
        if field not in applicant:
            raise ValueError(f"Missing required field: {field}")
        if applicant[field] is None or applicant[field] == "":
            raise ValueError(f"Empty required field: {field}")

    # Step 3: Check data types
    
    if not isinstance(applicant["customer_id"], (str)):
        raise ValueError("customer_id must be string")

    if not applicant["customer_id"].strip():
        raise ValueError("customer id cannot be empty")
    
    if not isinstance(applicant["name"], (str)):
        raise ValueError("name must be string")

    if not applicant["name"].strip():
        raise ValueError("Name cannot be empty")

    age = applicant["age"]

    if isinstance(age, bool) or not isinstance(age, (int, float)):
        raise ValueError("Age must be numeric")
    if type(applicant["age"]) != int:
        raise ValueError("Age must be an integer")


    value = applicant["monthly_income"]

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Monthly income must be numeric")
    if not math.isfinite(value):
        raise ValueError("Value must be finite")
    
    value = applicant["monthly_expenses"]

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Monthly expenses must be numeric")
    
    if not math.isfinite(value):
        raise ValueError("Value must be finite")
    value = applicant["existing_emi"]

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("existing emi must be numeric")
    if not math.isfinite(value):
        raise ValueError("Value must be finite")

    value = applicant["loan_amount"]

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("loan amount must be numeric")
    if not math.isfinite(value):
        raise ValueError("Value must be finite")
    value = applicant["loan_tenure_months"]

    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("Loan tenure must be an integer")
    

    value = applicant["annual_interest_rate"]

    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Annual interest rate must be numeric")

    if not math.isfinite(value):
        raise ValueError("Annual interest rate must be finite")

    if value < 0:
        raise ValueError("Annual interest rate cannot be negative")
    # Step 4: Check valid ranges

    if applicant["age"] < 18 or applicant["age"] > 100:
        raise ValueError("Applicant's Age should be between 18 and 100")
    if applicant["monthly_income"] <= 0:
        raise ValueError("Applicant's Monlthy Income should be greater than zero")
    if applicant["monthly_expenses"] < 0:
        raise ValueError("Applicant's Monthly Expenses should be greater than or equal to 0")
    if applicant['existing_emi'] < 0:
        raise ValueError("Applicant's existing emi should be greater than or equal to 0")
    if applicant["loan_amount"] <= 0:
        raise ValueError("loan amount should be greater than 0")
    if applicant["loan_tenure_months"] <= 0:
        raise ValueError("Loan tenure should be atleast one month")

    return True

def calculate_disposable_income(income, expenses, existing_emi):

    if income <= 0:
        raise ValueError("Income must be greater than zero")

    if expenses < 0:
        raise ValueError("Expenses must be greater than or equal to zero")

    if existing_emi < 0:
        raise ValueError("Existing EMI must be greater than or equal to zero")

    disposable_income = income - (expenses + existing_emi)

    return disposable_income


def calculate_disposable_income_from_application(applicant):

    validate_application(applicant)

    income = applicant["monthly_income"]
    expenses = applicant["monthly_expenses"]
    existing_emi = applicant["existing_emi"]

    return calculate_disposable_income(
        income,
        expenses,
        existing_emi
    )

def calculate_emi(principal, annual_rate, months):

    for name, value in [
        ("Principal", principal),
        ("Annual rate", annual_rate)
    ]:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be numeric")

        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite")

    if isinstance(months, bool) or not isinstance(months, int):
        raise ValueError("Months must be an integer")

    if principal <= 0:
        raise ValueError("Principal must be greater than zero")

    if annual_rate < 0:
        raise ValueError("Annual rate cannot be negative")

    if months <= 0:
        raise ValueError("Months must be positive")

    if annual_rate == 0:
        return round(principal / months, 2)

    monthly_rate = annual_rate / (12 * 100)

    emi = (
        principal * monthly_rate * (1 + monthly_rate) ** months
    ) / (
        (1 + monthly_rate) ** months - 1
    )

    return round(emi, 2)

def calculate_emi_from_application(applicant):
    validate_application(applicant)

    return calculate_emi(
        applicant["loan_amount"],
        applicant["annual_interest_rate"],
        applicant["loan_tenure_months"]
    )
def calculate_dti(monthly_debt_payment, monthly_income):

    for name, value in [
        ("Monthly debt payment", monthly_debt_payment),
        ("Monthly income", monthly_income)
    ]:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be numeric")

        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite")

    if monthly_debt_payment < 0:
        raise ValueError("Monthly debt payment cannot be negative")

    if monthly_income <= 0:
        raise ValueError("Monthly income must be greater than zero")

    return round(monthly_debt_payment / monthly_income, 4)

def calculate_dti_from_applicant(applicant):
    validate_application(applicant)

    emi = calculate_emi_from_application(applicant)

    total_monthly_debt = emi + applicant["existing_emi"]

    return calculate_dti(
        total_monthly_debt,
        applicant["monthly_income"]
    )

def assess_loan_affordability(applicant):
    validate_application(applicant)

    di = calculate_disposable_income(
        applicant["monthly_income"],
        applicant["monthly_expenses"],
        applicant["existing_emi"]
    )

    pemi = calculate_emi(
        applicant["loan_amount"],
        applicant["annual_interest_rate"],
        applicant["loan_tenure_months"]
    )

    tmd = applicant["existing_emi"] + pemi

    dti = calculate_dti(
        tmd,
        applicant["monthly_income"]
    )

    return {
        "disposable_income": di,
        "proposed_emi": pemi,
        "total_monthly_debt": tmd,
        "dti": dti
    }

def check_loan_eligibility(applicant):
    # Get affordability assessment
    assessment = assess_loan_affordability(applicant)

    # Create a list to store issues
    issues = []
    # Check minimum income
    if applicant["monthly_income"] < 20000:
        issues.append("Monthly income must be at least 20000")
    # Check maximum DTI
    if assessment["dti"] > 0.4:
        issues.append("DTI exceeds the maximum allowed limit of 40%")
    # Check disposable income
    if assessment["disposable_income"] <= 0:
        issues.append("Insufficient disposable income")
    # Return eligibility assessment
    return {
        "eligible_for_review" : len(issues) == 0,
        "issues" : issues,
        "affordability" : assessment
    }

applicant = {
    "customer_id": "C001",
    "name": "Rahul",
    "age": 25,
    "monthly_income": 50000,
    "monthly_expenses": 15000,
    "existing_emi": 8000,
    "loan_amount": 500000,
    "loan_tenure_months": 60,
    "annual_interest_rate": 10
}

try:
    validity = validate_application(applicant)
    if validity:
        print("Application is Valid")
    result = calculate_disposable_income_from_application(applicant)
    print("Disposable Income:", result)
    emi = calculate_emi_from_application(applicant)
    print(emi)
    dti = calculate_dti_from_applicant(applicant)
    print("DTI:", dti)
    assessment = assess_loan_affordability(applicant)

    for key, value in assessment.items():
        if key != "dti":
            print(key, ":", value)
        else:
            print(f"DTI: {assessment['dti'] * 100:.2f}%")
    eligibility = check_loan_eligibility(applicant)
    for key, value in eligibility.items():
        print(key, ":", value)
except ValueError as error:
    print("Invalid application:", error)


create_table()
insert_application(applicant)
applications = get_all_applications()
for application in applications:
    print(application)