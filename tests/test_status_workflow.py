from app.services import loan_service
def test_valid_status_transition(monkeypatch):
    application = {
        "customer_id": "C001",
        "name": "Rahul",
        "application_status": "SUBMITTED"
    }
    monkeypatch.setattr(
        loan_service,
        "get_application_by_customer_id",
        lambda customer_id: application
    )
    monkeypatch.setattr(
        loan_service,
        "update_application_status_db",
        lambda *args, **kwargs: True
    )

    result = loan_service.change_application_status_service(
        customer_id="C001",
        new_status="DOCUMENT_REVIEW",
        changed_by="officer_01",
        reason="Documents received"
    )
    assert result["old_status"] == "SUBMITTED"
    assert result["new_status"] == "DOCUMENT_REVIEW"

def test_invalid_status_transition(monkeypatch):
    application = {
        "customer_id": "COO1",
        "name": "Rahul",
        "application_status": "SUBMITTED"
    }

    monkeypatch.setattr(
        loan_service,
        "get_application_by_customer_id",
        lambda customer_id: application
    )

    try:
        loan_service.change_application_status_service(
            customer_id="C001",
            new_status="APPROVED",
            changed_by="officer_01"
        )
        assert False, "Expected ValueError"
    except ValueError:
        assert True