from app.document_processing.salary_extractor import (
    prepare_salary_data_for_comparison
)


def test_net_salary_is_used_for_comparison():
    extracted_data = {
        "applicant_name": "Rahul",
        "basic_salary": 30000,
        "gross_salary": 55000,
        "net_salary": 47000,
        "employer": "ABC Technologies"
    }

    result = prepare_salary_data_for_comparison(extracted_data)

    assert result["applicant_name"] == "Rahul"
    assert result["monthly_income"] == 47000
    assert result["income_source_field"] == "net_salary"
    assert result["income_comparison_available"] is True


def test_missing_net_salary_is_not_replaced_by_gross_salary():
    extracted_data = {
        "applicant_name": "Rahul",
        "gross_salary": 55000,
        "net_salary": None
    }

    result = prepare_salary_data_for_comparison(extracted_data)

    assert result["monthly_income"] is None
    assert result["income_comparison_available"] is False