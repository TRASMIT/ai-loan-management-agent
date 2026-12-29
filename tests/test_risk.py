from types import SimpleNamespace
import pytest
from ml.predict import prepare_features

@pytest.fixture
def sample_application():
    return SimpleNamespace(
        monthly_income=50000,
        loan_amount=500000,
        loan_tenure_months=60,
        existing_monthly_debt=10000,
        employment_years=5,
        previous_missed_payments=2,
        previous_defaults=0
    )

def test_prepare_features(sample_application):
    feature = prepare_features(sample_application)
    assert feature.shape == (1,8)
    assert list(feature.columns) == [
        "monthly_income",
        "loan_amount",
        "loan_tenure_months",
        "existing_monthly_debt",
        "employment_years",
        "previous_missed_payments",
        "previous_defaults",
        "dti"
    ]

def test_dti_calculations(sample_application):
    features = prepare_features(sample_application)
    assert features.loc[0,"dti"] == pytest.approx(0.20)

def test_invalid_income_rejected():
    from app.models.risk import RiskPredictionRequest
    with pytest.raises(Exception):
        RiskPredictionRequest(
            monthly_income=-50000,
            loan_amount=500000,
            loan_tenure_months=60,
            existing_monthly_debt=10000,
            employment_years=5,
            previous_missed_payments=2,
            previous_defaults=0
        )