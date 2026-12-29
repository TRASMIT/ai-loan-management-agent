from pathlib import Path
import joblib

BASE_DIR = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    BASE_DIR
    / "ml"
    / "artifacts"
    / "document_classifier.joblib"
)

_model = None

def load_document_model():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "Document classification model not found. "
                "Train the model first."
            )
        _model = joblib.load(MODEL_PATH)
    return _model
def predict_document_type(text):
    if not text or not text.strip():
        return{
            "document_type": "UNKNOWN",
            "confidence": 0.0
        }
    model = load_document_model()
    probabilities = model.predict_proba([text])[0]
    best_index = probabilities.argmax()
    predicted_class = model.classes_[best_index]
    confidence = float(probabilities[best_index])
    return{
        "document_type": predicted_class,
        "confidence": round(confidence, 4)
    }