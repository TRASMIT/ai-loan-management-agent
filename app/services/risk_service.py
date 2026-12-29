from pathlib import Path
import joblib
import pandas as pd
from ml.predict import predict
from app.database.db import save_ml_prediction_db

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = BASE_DIR / "ml" / "artifacts" / "random_forest.joblib"

model = None

def load_risk_model():
    global model
    if model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model file not found: {MODEL_PATH}"
            )
        model = joblib.load(MODEL_PATH)
    return model

def predict_loan_risk(application):

    result = predict(application)

    prediction = result["predicted_class"]

    return {
        "predicted_class": prediction,

        "default_probability": (
            result["default_probability"]
        ),

        "model_signal": (
            "HIGHER_RISK_SIGNAL"
            if prediction == 1
            else "LOWER_RISK_SIGNAL"
        ),

        "disclaimer": (
            "Experimental prediction from synthetic data. "
            "Not a credit decision."
        )
    }


def save_prediction_history(
    customer_id,
    officer_id,
    input_data,
    result
):

    return save_ml_prediction_db(
        customer_id=customer_id,
        officer_id=officer_id,
        model_version="random_forest_v1",
        input_data=input_data,
        predicted_class=result["predicted_class"],
        default_probability=result["default_probability"],
        model_signal=result["model_signal"]
    )
