from fastapi.testclient import TestClient

from app.api import app
from app.core.dependencies import get_current_user

client = TestClient(app)

def test_document_analysis(monkeypatch):
    def fake_analyze_document(uploaded_file, customer_id):
        return{
            "file_name": uploaded_file.filename,
            "total_pages": 1,
            "extracted_data": {
                "applicant_name": "Rahul Sharma",
                "monthly_income": 50000
            },
            "missing_fields": [],
            "validation": {"valid": True},
            "requires_human_review": False,

        }
    async def fake_service(uploaded_file, customer_id):
        return fake_analyze_document(uploaded_file, customer_id)

    monkeypatch.setattr(
        "app.api.analyze_loan_document",
        fake_service
    )
    app.dependency_overrides[get_current_user] = lambda: {
        "user_id": "OFFICER001",
        "username": "officer",
        "role": "LOAN_OFFICER"
    }

    try:
        response = client.post(
            "/documents/analyze",
            files={
                "file": (
                    "loan.pdf",
                    b"%PDF-1.4 fake test content",
                    "application/pdf"
                )
            }
        )

        assert response.status_code == 200
        result = response.json()["result"]
        assert result["extracted_data"]["monthly_income"] == 50000
        assert result["validation"]["valid"] is True

    finally:
        app.dependency_overrides.pop(get_current_user, None)
    