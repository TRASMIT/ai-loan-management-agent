from app.document_processing.discrepancy_detector import(
    verify_loan_documents
)

def test_matching_document():
    application = {
        "name": "Rahul Sharma",
        "monthly_income": 50000
    }
    salary_slip = {
        "applicant_name": "RAHUL SHARMA",
        "monthly_income": 50000
    }
    result = verify_loan_documents(
        application,
        salary_slip
    )

    assert result["matches"] == 2
    assert result["discrepancies"] ==0
    assert result["requires_human_review"] is False

def test_income_discrepancy():
    application = {
        "name": "Rahul Sharma",
        "monthly_income": 50000
    }

    salary_slip = {
        "applicant_name": "Rahul Sharma",
        "monthly_income": 45000
    }

    result = verify_loan_documents(application, salary_slip)

    assert result["discrepancies"] == 1
    assert result["requires_human_review"] is True

def test_missing_income():
    application = {
        "name": "Rahul Sharma",
        "monthly_income": 50000
    }

    salary_slip = {
        "applicant_name": "Rahul Sharma",
        "monthly_income": None
    }

    result = verify_loan_documents(application, salary_slip)

    assert result["missing_information"] == 1
    assert result["requires_human_review"] is True
