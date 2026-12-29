import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.metrics import classification_report, accuracy_score
import matplotlib.pyplot as plt

data = pd.read_csv("data/loan_risk_dataset.csv")

data["dti"] = (
    data["existing_monthly_debt"]/
    data["monthly_income"]
)

X = data.drop("defaulted", axis=1)
y = data["defaulted"]

X_train, X_test, y_train, y_test =train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

model = DecisionTreeClassifier(
    criterion="gini",
    max_depth=4,
    min_samples_split=10,
    random_state=42
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)

print("Accuracy:", accuracy_score(y_test, predictions))

print(classification_report(
    y_test, predictions,
    zero_division=0
))

plt.figure(figsize=(20,10))

plot_tree(
    model,
    feature_names=X.columns,
    class_names=["Non-default", "Default"],
    filled=True,
    rounded=True,
    fontsize=8
    )
plt.show()