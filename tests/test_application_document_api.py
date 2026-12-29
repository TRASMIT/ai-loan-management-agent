from fastapi.testclient import TestClient
from app.api import app
from app.core.dependencies import get_current_user
import app.api as api_module

client = TestClient(app)

def test_application_document_analysis(monkeypatch):
    monkeypatch.setattr(
        api_module,
        "get_application_by_customer_id",
        lambda customer_id: {
            "customer_id": customer_id,
            "name": "Rahul Sharma",
            "income": 50000,
            "expenses": 15000
        }
    )

    async def fake_analysis(uploaded_file, application):
        return{
            "file_name": uploaded_file.filename,
            "extracted_data": {
                "applicant_name": "Rahul Sharma",
                "monthly_income": 45000
            },
            "discrepancy_report": {
                "requires_human_review": True
            },
            "requires_human_review": True
        }
    monkeypatch.setattr(
        api_module,
        "analyze_document_for_application",
        fake_analysis
    )

    app.dependency_overrides[get_current_user] = lambda: {
        "user_id": "OFFICER001",
        "username": "officer",
        "role": "LOAN_OFFICER"
    }

    try:
        response = client.post(
            "/applications/C001/documents/analyze",
            files={
                "file": (
                    "salary_slip.pdf",
                    b"%PDF-1.4 fake test content",
                    "application/pdf"
                )
            }
        )

        assert response.status_code == 200

        result = response.json()["result"]

        assert result["extracted_data"]["monthly_income"] == 45000
        assert result["requires_human_review"] is True
    finally:
        app.dependency_overrides.pop(
            get_current_user,
            None
        )

def test_application_document_not_found(monkeypatch):
    monkeypatch.setattr(
        api_module,
        "get_application_by_customer_id",
        lambda customer_id: None
    )
    app.dependency_overrides[get_current_user] = lambda: {
        "user_id": "OFFICER001",
        "username": "officer",
        "role": "LOAN_OFFICER"
    }

    try:
        response = client.post(
            "/applications/UNKNOWN/documents/analyze",
            files={
                "file":(
                    "salary_slip.pdf",
                    b"%PDF-1.4 fake test content",
                    "application/pdf"
                )
            }
        )
        assert response.status_code == 404
    finally:
        app.dependency_overrides.pop(
            get_current_user,
            None
        )