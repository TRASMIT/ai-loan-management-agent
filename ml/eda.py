import pandas as pd
import matplotlib.pyplot as plt

data = pd.read_csv("data/loan_risk_dataset.csv")

print(data.head())

print(data.describe())

plt.figure(figsize=(8, 5))

plt.hist(
    data["monthly_income"],
    bins=20,
    edgecolor="black"
)

plt.xlabel("Monthly Income")
plt.ylabel("Number of Applicants")
plt.title("Distribution of Monthly Income")

plt.show()

plt.figure(figsize=(8, 5))

plt.boxplot(data["loan_amount"])

plt.ylabel("Loan Amount")
plt.title("Loan Amount Distribution")

plt.show()

print(data["defaulted"].value_counts())

data["defaulted"].value_counts().plot(
    kind="bar"
)

plt.xlabel("Defaulted")
plt.ylabel("Number of Loans")
plt.title("Loan Default Distribution")

plt.show()

correlation = data.corr(numeric_only=True)

print(correlation)

plt.figure(figsize=(10, 7))

plt.imshow(correlation, cmap="coolwarm")

plt.colorbar()

plt.xticks(
    range(len(correlation.columns)),
    correlation.columns,
    rotation=90
)

plt.yticks(
    range(len(correlation.columns)),
    correlation.columns
)

plt.title("Feature Correlation Matrix")

plt.tight_layout()
plt.show()

default_by_missed_payments = (
    data.groupby("previous_missed_payments")["defaulted"]
    .mean()
)

print(default_by_missed_payments)

default_by_missed_payments.plot(
    kind="bar",
    figsize=(8, 5)
)

plt.xlabel("Previous Missed Payments")
plt.ylabel("Default Rate")
plt.title("Default Rate by Missed Payments")

plt.show()