from app.document_processing.salary_extractor import(
    validate_salary_information
)

def test_valid_salary_information():
    data = {
        "applicant_name": "Rahul",
        "basic_salary": 30000,
        "gross_salary": 55000,
        "net_salary": 47000
    }

    result = validate_salary_information(data)
    assert result["valid"] is True
    assert result["requires_human_review"] is False

def test_missing_net_salary():
    data = {
        "applicant_name": "Rahul",
        "basic_salary": 30000,
        "gross_salary": 55000,
        "net_salary": None
    }
    result = validate_salary_information(data)
    assert result["valid"] is False
    assert "Net salary is missing." in result["errors"]

def test_gross_salary_lower_than_net():
    data = {
        "applicant_name": "Rahul",
        "basic_salary": 30000,
        "gross_salary": 40000,
        "net_salary": 45000
    }

    result = validate_salary_information(data)

    assert result["valid"] is False
    assert result["requires_human_review"] is True

def test_missing_optional_salary_fields():
    data = {
        "applicant_name": "Rahul",
        "net_salary": 47000,
        "gross_salary": None,
        "basic_salary": None
    }

    result = validate_salary_information(data)

    assert result["valid"] is True
    assert len(result["warnings"]) == 2
    assert result["requires_human_review"] is True