from fastapi.testclient import TestClient
from app.api import app
import app.api as api_module
from app.core.dependencies import get_current_user

client = TestClient(app)

def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {
        "message": "Loan Management AI API is running"
    }

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"



def test_assessment_success(monkeypatch):
    mock_result = {
        "customer_id": "C001",
        "customer_name": "Rahul",
        "assessment_status": "PRELIMINARY",
        "initial_checks_passed": True,
        "issues": [],
        "affordability": {
            "disposable_income": 27000,
            "proposed_emi": 10623.52,
            "total_monthly_debt": 18623.52,
            "dti": 0.3725
        },
        "next_step": "Human loan officer review required"
    }

    def fake_assessment(customer_id, current_user_id):
        return mock_result

    monkeypatch.setattr(
    api_module,
    "assess_customer_application_service",
    fake_assessment
)

    api_module.app.dependency_overrides[get_current_user] = lambda: {
        "user_id": "USER001",
        "username": "testuser",
        "role": "CUSTOMER"
    }

    response = client.get("/applications/C001/assessment")

    assert response.status_code == 200
    assert response.json()["customer_id"] == "C001"

    api_module.app.dependency_overrides.clear()

def test_assessment_customer_not_found(monkeypatch):
    def fake_assessment(customer_id, current_user_id):
        return None

    monkeypatch.setattr(
    api_module,
    "assess_customer_application_service",
    fake_assessment
)

    api_module.app.dependency_overrides[get_current_user] = lambda: {
        "user_id": "USER001",
        "username": "testuser",
        "role": "CUSTOMER"
    }

    response = client.get("/applications/UNKNOWN/assessment")

    assert response.status_code == 404

    api_module.app.dependency_overrides.clear()

def test_unauthenticated_user_cannot_access_profile():
    response = client.get("/auth/me")
    assert response.status_code==401

def test_customer_cannot_access_officer_dashboard(monkeypatch):
    monkeypatch.setitem(
        api_module.app.dependency_overrides,
        get_current_user,
        lambda: {
            "user_id": "USER001",
            "username": "customer1",
            "role": "CUSTOMER"
        }
    )
    response = client.get("/officer/dashboard")
    assert response.status_code == 403

def test_office_can_access_officer_dashboard(monkeypatch):
    monkeypatch.setitem(
        api_module.app.dependency_overrides,
        get_current_user,
        lambda: {
            "user_id": "OFFICER001",
            "username": "officer1",
            "role": "LOAN_OFFICER"
        }
    )
    response = client.get("/officer/dashboard")
    assert response.status_code == 200
    assert response.json()["officer"] == "officer1"

def test_customer_cannot_access_another_users_application(monkeypatch):
    def fake_get_customer_application(customer_id, current_user_id):
        return None

    monkeypatch.setattr(
        api_module,
        "get_customer_application_service",
        fake_get_customer_application
    )

    monkeypatch.setitem(
        api_module.app.dependency_overrides,
        get_current_user,
        lambda: {
            "user_id": "USER001",
            "username": "customer1",
            "role": "CUSTOMER"
        }
    )
    response = client.get("/applications/C002")
    assert response.status_code == 404

def test_customer_cannot_change_application_status(monkeypatch):
    monkeypatch.setitem(
        api_module.app.dependency_overrides,
        get_current_user,
        lambda: {
            "user_id": "USER001",
            "username": "customer1",
            "role": "CUSTOMER"
        }
    )

    response = client.patch(
        "/applications/C001/status",
        json={
            "new_status": "DOCUMENT_REVIEW",
            "reason": "Document received"
        }
    )

    assert response.status_code == 403