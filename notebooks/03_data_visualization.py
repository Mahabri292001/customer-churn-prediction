import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Load cleaned dataset
df = pd.read_csv("data/cleaned_customer_churn.csv")

sns.set_theme(style="whitegrid")

# 1. Churn Distribution
plt.figure(figsize=(7, 5))
sns.countplot(data=df, x="Churn")
plt.title("Customer Churn Distribution")
plt.savefig("data/churn_distribution.png")
plt.show()

# 2. Contract vs Churn
plt.figure(figsize=(8, 5))
sns.countplot(data=df, x="Contract", hue="Churn")
plt.title("Contract Type vs Customer Churn")
plt.xticks(rotation=15)
plt.savefig("data/contract_vs_churn.png")
plt.show()

# 3. Monthly Charges vs Churn
plt.figure(figsize=(8, 5))
sns.boxplot(data=df, x="Churn", y="MonthlyCharges")
plt.title("Monthly Charges vs Customer Churn")
plt.savefig("data/monthly_charges_vs_churn.png")
plt.show()

# 4. Tenure vs Churn
plt.figure(figsize=(8, 5))
sns.boxplot(data=df, x="Churn", y="tenure")
plt.title("Customer Tenure vs Churn")
plt.savefig("data/tenure_vs_churn.png")
plt.show()

print("All visualizations created successfully!")