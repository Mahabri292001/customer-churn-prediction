import pandas as pd

# Load dataset
df = pd.read_csv("data/Telco-Customer-Churn.csv")

# Dataset overview
print("\n===== DATASET INFORMATION =====")
print("Shape:", df.shape)

print("\n===== DATA TYPES =====")
print(df.dtypes)

print("\n===== MISSING VALUES =====")
print(df.isnull().sum())

print("\n===== DUPLICATE RECORDS =====")
print(df.duplicated().sum())

print("\n===== CUSTOMER CHURN DISTRIBUTION =====")
print(df["Churn"].value_counts())

print("\n===== CHURN PERCENTAGE =====")
print(df["Churn"].value_counts(normalize=True) * 100)

print("\n===== NUMERICAL SUMMARY =====")
print(df.describe())

print("\n===== CUSTOMER CONTRACT ANALYSIS =====")
print(pd.crosstab(df["Contract"], df["Churn"]))

print("\n===== MONTHLY CHARGES BY CHURN =====")
print(df.groupby("Churn")["MonthlyCharges"].mean())