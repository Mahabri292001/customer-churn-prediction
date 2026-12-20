import pandas as pd

# Load dataset
df = pd.read_csv("data/Telco-Customer-Churn.csv")

print("Original Shape:", df.shape)

# Remove customer ID
df.drop("customerID", axis=1, inplace=True)

# Convert TotalCharges into numeric
df["TotalCharges"] = pd.to_numeric(
    df["TotalCharges"], errors="coerce"
)

# Check missing values
print("\nMissing Values Before Cleaning:")
print(df.isnull().sum())

# Remove missing records
df.dropna(inplace=True)

# Remove duplicate records
df.drop_duplicates(inplace=True)

print("\nMissing Values After Cleaning:")
print(df.isnull().sum().sum())

print("\nDuplicate Records:", df.duplicated().sum())

print("\nFinal Dataset Shape:", df.shape)

# Save cleaned dataset
df.to_csv("data/cleaned_customer_churn.csv", index=False)

print("\nCleaned dataset saved successfully!")