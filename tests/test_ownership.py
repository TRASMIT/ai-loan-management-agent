from app.services import loan_service
import app.services.loan_service as loan_service

def test_customer_can_access_own_application(monkeypatch):
    application = {
        "customer_id": "APP001",
        "owner_user_id": "USER001",
        "name": "Rahul",
        "application_status": "SUBMITTED"

    }
    monkeypatch.setattr(
        loan_service,
        "get_application_by_customer_id",
        lambda customer_id: application
    )
    result = loan_service.get_customer_application_service(
        "APP001",
        "USER001"
    )
    assert result is not None
    assert result["owner_user_id"] == "USER001"

def test_customer_cannot_access_another_users_application(monkeypatch):
    application = {
        "customer_id": "APP001",
        "owner_user_id": "USER001",
        "name": "Rahul",

    }
    monkeypatch.setattr(
        loan_service,
        "get_application_by_customer_id",
        lambda customer_id: application
    )
    result = loan_service.get_customer_application_service("APP001","USER002")
    assert result is None

def test_customer_can_access_own_application_status(monkeypatch):
    monkeypatch.setattr(
        loan_service,
        "get_customer_application_service",
        lambda customer_id, user_id: {
            "customer_id": customer_id,
            "own_user_id": user_id
        }
    )
    monkeypatch.setattr(
        loan_service,
        "get_application_status_service",
        lambda customer_id: {
            "customer_id": customer_id,
            "status": "SUBMITTED"            
        }
    )
    result = loan_service.get_customer_application_status_service(
        "C001",
        "USER001"
    )
    assert result is not None
    assert result["status"] == "SUBMITTED"

def test_customer_cannot_access_another_users_status(monkeypatch):
    monkeypatch.setattr(
        loan_service,
        "get_customer_application_service",
        lambda customer_id, user_id: None
    )

    result = loan_service.get_customer_application_status_service("C002", "USER001")
    assert result is None

def test_customer_can_access_own_application_history(monkeypatch):
    monkeypatch.setattr(
        loan_service,
        "get_customer_application_service",
        lambda customer_id, user_id: {
            "customer_id": customer_id,
            "owner_user_id": user_id
        }
    )

    monkeypatch.setattr(
        loan_service,
        "get_application_history_service",
        lambda customer_id: [
            {
                "old_status": None,
                "new_status": "SUBMITTED"
            },
            {
                "old_status": "SUBMITTED",
                "new_status": "DOCUMENT_REVIEW"
            }
        ]
    )
    result = loan_service.get_customer_application_history_service("C001", "USER001")
    assert result is not None
    assert len(result) == 2

def test_customer_cannot_access_another_users_history(monkeypatch):
    monkeypatch.setattr(
        loan_service,
        "get_customer_application_service",
        lambda customer_id, user_id: None
    )
    result = loan_service.get_customer_application_history_service(
        "C002",
        "USER001"
    )
    assert result is None