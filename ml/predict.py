from pathlib import Path
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    BASE_DIR / "ml" / "artifacts" / "random_forest.joblib"
)
_model = None
FEATURE_COLUMNS = [
    "monthly_income",
    "loan_amount",
    "loan_tenure_months",
    "existing_monthly_debt",
    "employment_years",
    "previous_missed_payments",
    "previous_defaults",
    "dti"
]

def load_model():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError("Trained model not found")
        _model = joblib.load(MODEL_PATH)
    return _model

def prepare_features(application):
    input_data = pd.DataFrame([{
        "monthly_income": application.monthly_income,
        "loan_amount": application.loan_amount,
        "loan_tenure_months": application.loan_tenure_months,
        "existing_monthly_debt": application.existing_monthly_debt,
        "employment_years": application.employment_years,
        "previous_missed_payments": application.previous_missed_payments,
        "previous_defaults": application.previous_defaults

    }])

    input_data["dti"] = (
        input_data["existing_monthly_debt"]/
        input_data["monthly_income"]
    )
    return input_data[FEATURE_COLUMNS]

def predict(application):
    model = load_model()
    input_data = prepare_features(application)
    prediction = int(model.predict(input_data)[0])
    probability = float(
        model.predict_proba(input_data)[0][1]
    )

    return{
        "predicted_class": prediction,
        "default_probability": round(probability, 4)
    }