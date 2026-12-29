import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import(
    roc_curve,
    roc_auc_score,
    ConfusionMatrixDisplay
)
import pandas as pd
data = pd.read_csv("data/loan_risk_dataset.csv")

data["dti"] = (data["existing_monthly_debt"]/data["monthly_income"])

X = data.drop("defaulted", axis=1)
y = data["defaulted"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42,stratify=y)
from sklearn.pipeline import Pipeline
model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(max_iter=1000))
])

model.fit(X_train, y_train)

y_pred = model.predict(X_test)

y_prob = model.predict_proba(X_test)[:,1]

fpr, tpr, thresholds = roc_curve(y_test, y_prob)

auc_value = roc_auc_score(y_test, y_prob)

plt.plot(fpr, tpr, label=f"Logistic Regression (AUC={auc_value:3f})")
plt.plot([0,1],[0,1], linestyle="--")

plt.xlabel("False Positive Rate")
plt.ylabel("True Positive Rate")
plt.title("ROC Curve")
plt.legend()
plt.show()

ConfusionMatrixDisplay.from_predictions(y_test,y_pred)
plt.title("Confusion Matrix")
plt.show()
# Default threshold is 0.5
y_pred_35 = (y_prob >= 0.35).astype(int)

from sklearn.metrics import classification_report

print(classification_report(y_test, y_pred_35))