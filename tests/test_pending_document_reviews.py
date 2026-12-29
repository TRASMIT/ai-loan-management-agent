
import sqlite3

from app.database import db


def test_pending_reviews_are_retrieved(tmp_path, monkeypatch):
    # Step 1: Create an isolated temporary database
    database_path = tmp_path / "test_reviews.db"

    def get_test_connection():
        return sqlite3.connect(database_path)

    # Make database functions use the temporary database
    monkeypatch.setattr(
        db,
        "get_connection",
        get_test_connection
    )

    # Step 2: Create the document review table
    db.create_document_reviews_table()

    # Step 3: Insert a pending review
    pending_id = db.save_document_review_db(
        customer_id="C001",
        file_name="salary_slip.pdf",
        document_type="SALARY_SLIP",
        extracted_data={
            "applicant_name": "Rahul",
            "net_salary": 47000
        },
        validation_data={"valid": True},
        discrepancy_data={"requires_human_review": True}
    )

    # Step 4: Insert another review
    reviewed_id = db.save_document_review_db(
        customer_id="C002",
        file_name="salary_slip_2.pdf",
        document_type="SALARY_SLIP",
        extracted_data={
            "applicant_name": "Amit",
            "net_salary": 50000
        }
    )

    # Step 5: Change the second review's status
    db.update_document_review_db(
        review_id=reviewed_id,
        reviewer_id="OFFICER001",
        review_status="REVIEWED",
        reviewer_comment="Document checked."
    )

    # Step 6: Retrieve pending reviews
    results = db.get_pending_document_reviews_db()

    # Step 7: Verify the results
    assert len(results) == 1
    assert results[0]["review_id"] == pending_id
    assert results[0]["customer_id"] == "C001"
    assert results[0]["review_status"] == "PENDING"
    assert results[0]["extracted_data"]["net_salary"] == 47000

def setup_test_database(tmp_path, monkeypatch):
    database_path = tmp_path / "test_reviews.db"

    def get_test_connection():
        return sqlite3.connect(database_path)

    monkeypatch.setattr(
        db,
        "get_connection",
        get_test_connection
    )

    db.create_document_reviews_table()

    return database_path


def test_review_can_be_marked_as_reviewed(
    tmp_path,
    monkeypatch
):
    setup_test_database(tmp_path, monkeypatch)

    review_id = db.save_document_review_db(
        customer_id="C001",
        file_name="salary_slip.pdf",
        document_type="SALARY_SLIP",
        extracted_data={
            "applicant_name": "Rahul",
            "net_salary": 47000
        }
    )

    result = db.update_document_review_db(
        review_id=review_id,
        reviewer_id="OFFICER001",
        review_status="REVIEWED",
        reviewer_comment="Salary verified."
    )

    assert result is True

    review = db.get_document_review_db(review_id)

    assert review["review_status"] == "REVIEWED"
    assert review["reviewer_id"] == "OFFICER001"
    assert review["reviewer_comment"] == "Salary verified."


def test_review_can_be_marked_for_correction(
    tmp_path,
    monkeypatch
):
    setup_test_database(tmp_path, monkeypatch)

    review_id = db.save_document_review_db(
        customer_id="C002",
        file_name="salary_slip.pdf",
        document_type="SALARY_SLIP",
        extracted_data={
            "applicant_name": "Amit",
            "net_salary": 50000
        }
    )

    result = db.update_document_review_db(
        review_id=review_id,
        reviewer_id="OFFICER001",
        review_status="NEEDS_CORRECTION",
        reviewer_comment="Please upload a clearer salary slip."
    )

    assert result is True

    review = db.get_document_review_db(review_id)

    assert review["review_status"] == "NEEDS_CORRECTION"


def test_nonexistent_review_cannot_be_updated(
    tmp_path,
    monkeypatch
):
    setup_test_database(tmp_path, monkeypatch)

    result = db.update_document_review_db(
        review_id=999,
        reviewer_id="OFFICER001",
        review_status="REVIEWED",
        reviewer_comment="Checked."
    )

    assert result is False
