
import math


def calculate_emi(principal, annual_rate, months):

    if principal <= 0:
        raise ValueError("Principal must be greater than zero")

    if annual_rate < 0:
        raise ValueError("Annual rate cannot be negative")

    if months <= 0:
        raise ValueError("Months must be positive")

    # Special case: zero interest
    if annual_rate == 0:
        return round(principal / months, 2)

    # Convert annual interest rate into monthly rate
    monthly_rate = annual_rate / (12 * 100)

    # EMI formula
    emi = (
        principal
        * monthly_rate
        * (1 + monthly_rate) ** months
    ) / (
        (1 + monthly_rate) ** months - 1
    )

    return round(emi, 2)


def calculate_disposable_income(income, expenses, existing_emi):

    return income - expenses - existing_emi


def calculate_dti(monthly_debt_payment, monthly_income):

    if monthly_income <= 0:
        raise ValueError("Monthly income must be greater than zero")

    return round(monthly_debt_payment / monthly_income, 4)


def assess_loan_affordability(applicant):

    disposable_income = calculate_disposable_income(
        applicant["monthly_income"],
        applicant["monthly_expenses"],
        applicant["existing_emi"]
    )

    proposed_emi = calculate_emi(
        applicant["loan_amount"],
        applicant["annual_interest_rate"],
        applicant["loan_tenure_months"]
    )

    total_monthly_debt = (
        applicant["existing_emi"] + proposed_emi
    )

    dti = calculate_dti(
        total_monthly_debt,
        applicant["monthly_income"]
    )

    return {
        "disposable_income": disposable_income,
        "proposed_emi": proposed_emi,
        "total_monthly_debt": round(total_monthly_debt, 2),
        "dti": dti
    }


def check_loan_eligibility(applicant):

    assessment = assess_loan_affordability(applicant)

    issues = []

    if applicant["monthly_income"] < 20000:
        issues.append(
            "Monthly income must be at least 20000"
        )

    if assessment["dti"] > 0.4:
        issues.append(
            "DTI exceeds the maximum allowed limit of 40%"
        )

    if assessment["disposable_income"] <= 0:
        issues.append(
            "Insufficient disposable income"
        )

    return {
        "initial_checks_passed": len(issues) == 0,
        "issues": issues,
        "affordability": assessment
    }
