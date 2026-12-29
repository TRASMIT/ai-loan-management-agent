
from app.database.db import (
    create_document_reviews_table,
    save_document_review_db,
    get_document_review_db,
    update_document_review_db
)


def test_document_review_lifecycle():
    create_document_reviews_table()

    # Use an existing customer ID from your test database.
    customer_id = "C001"

    review_id = save_document_review_db(
        customer_id=customer_id,
        file_name="salary_slip.pdf",
        document_type="SALARY_SLIP",
        extracted_data={
            "applicant_name": "Rahul",
            "net_salary": 47000
        },
        validation_data={
            "valid": True,
            "warnings": []
        },
        discrepancy_data={
            "status": "DISCREPANCY",
            "requires_human_review": True
        }
    )

    assert isinstance(review_id, int)

    review = get_document_review_db(review_id)

    assert review is not None
    assert review["customer_id"] == customer_id
    assert review["extracted_data"]["net_salary"] == 47000
    assert review["review_status"] == "PENDING"

    updated = update_document_review_db(
        review_id=review_id,
        reviewer_id="OFFICER001",
        review_status="REVIEWED",
        reviewer_comment="Salary details inspected."
    )

    assert updated is True

    review = get_document_review_db(review_id)

    assert review["review_status"] == "REVIEWED"
    assert review["reviewer_id"] == "OFFICER001"
