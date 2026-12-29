import pandas as pd

data = pd.read_csv("data/loan_risk_dataset.csv")

print("\nFIRST FIVE ROWS")
print(data.head())

print("\nDATASET SHAPE")
print(data.shape)

print("\nCOLUMNS")
print(data.columns.tolist())

print("\nDATA TYPES")
print(data.dtypes)

print("\nMISSING VALUES")
print(data.isnull().sum())

print("\nSTATISTICAL SUMMARY")
print(data.describe())

print("\nDEFAULTED DISTRIBUTION")
print(data["defaulted"].value_counts())

print("\nDEFAULT PROPORTIONS")
print(data["defaulted"].value_counts(normalize=True))

