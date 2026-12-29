import pandas as pd

import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import(
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report
)

data = pd.read_csv("data/loan_risk_dataset.csv")

data["dti"] = (
    data["existing_monthly_debt"]/
    data["monthly_income"]
)

X = data.drop("defaulted", axis=1)
y = data["defaulted"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=8,
    min_samples_leaf=4,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)
probabilities = model.predict_proba(X_test)[:,1]
print("Accuracy:", accuracy_score(y_test, predictions))
print("precision:", precision_score(y_test, predictions, zero_division=0))
print("Recall:", recall_score(y_test, predictions, zero_division=0))
print("F1:", f1_score(y_test, predictions, zero_division=0))
print("ROC-AUC:", roc_auc_score(y_test, probabilities))

print("\nClassification Report:")
print(classification_report(y_test, predictions, zero_division=0))
joblib.dump(model, "ml/artifacts/random_forest.joblib")
print("\nRandom Forest saved successfully!")

import json

from pathlib import Path


ARTIFACT_DIR = Path("ml/artifacts")
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

# Save model
model_path = ARTIFACT_DIR / "random_forest.joblib"

joblib.dump(model, model_path)

# Save metadata
metadata = {
    "model_name": "RandomForestClassifier",
    "model_version": "1.0.0",
    "dataset": "loan_risk_dataset.csv",
    "target": "defaulted",
    "test_auc": float(
        roc_auc_score(y_test, probabilities)
    ),
    "training_type": "synthetic_data"
}

metadata_path = ARTIFACT_DIR / "model_metadata.json"

with open(metadata_path, "w") as file:
    json.dump(metadata, file, indent=4)

print("Model saved:", model_path)
print("Metadata saved:", metadata_path)

import matplotlib.pyplot as plt

importance = pd.Series(
    model.feature_importances_,
    index=X.columns
).sort_values(ascending=True)

importance.plot(kind="barh")

plt.title("Random Forest Feature Importance")
plt.xlabel("Importance")
plt.show()