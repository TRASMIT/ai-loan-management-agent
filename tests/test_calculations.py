import pytest

from app.services.loan_calculations import(
    calculate_emi,
    calculate_disposable_income,
    calculate_dti,
    assess_loan_affordability,
    check_loan_eligibility
)

def test_emi_calculation():
    result = calculate_emi(500000,10,60)
    assert result == 10623.52

def test_emi_with_zero_interest():
    result = calculate_emi(120000,0,12)
    assert result == 10000

def test_disposable_income():
    result = calculate_disposable_income(50000,15000,8000)
    assert result == 27000

def test_dti_calculation():
    result = calculate_dti(20000,50000)
    assert result == 0.4

def test_loan_eligibility():
    applicant={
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
    result = check_loan_eligibility(applicant)
    assert result["initial_checks_passed"] is True
    assert result["issues"] == []

def test_dti_rejects_zero_income():
    with pytest.raises(ValueError):
        calculate_dti(10000,0)

def test_negative_interest_rejected():
    with pytest.raises(ValueError):
        calculate_emi(500000, -5, 60)