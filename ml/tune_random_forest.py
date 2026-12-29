import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score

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
    random_state=42,
    n_jobs=-1
)

parameters = {
    "n_estimators": [100,200],
    "max_depth": [4,8,None],
    "min_samples_split": [2,10],
    "min_samples_leaf": [1,4]
}
search = GridSearchCV(
    estimator=model,
    param_grid=parameters,
    cv=5,
    scoring="roc_auc",
    n_jobs=-1
)
search.fit(X_train, y_train)
best_model = search.best_estimator_

predictions = best_model.predict(X_test)
probabilities = best_model.predict_proba(X_test)[:,1]

print("Best parameters:", search.best_params_)
print("Best CV AUC:", search.best_score_)
print("Test AUC:", roc_auc_score(y_test, probabilities))

print(classification_report(
    y_test,
    predictions,
    zero_division=0
))
