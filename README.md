
# CHURN IQ – AI-Powered Customer Churn Prediction & Retention Intelligence

## Project Overview

CHURN IQ is a machine learning-based customer churn prediction platform designed to identify customers who are likely to leave a business.

The application analyzes customer information, predicts churn probabilities, categorizes customers into risk levels, and generates rule-based retention recommendations.

## Key Features

- Customer churn prediction using Machine Learning.
- Logistic Regression and Random Forest model comparison.
- Model optimization using probability thresholds.
- Customer risk classification: High, Medium, and Low.
- Interactive executive dashboard.
- Customer intelligence with search, filters, and pagination.
- Top 10 high-risk customer identification.
- Rule-based retention recommendation engine.
- CSV customer risk report export.
- Individual customer churn prediction through a web form.

## Technologies Used

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn, Plotly |
| Machine Learning | Scikit-learn |
| Web Framework | Flask |
| Frontend | HTML, CSS, JavaScript |
| Model Serialization | Joblib |
| Dataset | IBM Telco Customer Churn |

## Machine Learning Model Performance

### Logistic Regression

- Accuracy: 80.81%
- Precision: 67.00%
- Recall: 54.18%
- F1 Score: 59.91%

### Optimized Logistic Regression

- Accuracy: 77.53%
- Precision: 56.22%
- Recall: 68.19%
- F1 Score: 61.63%

The optimized model uses a 0.6 prediction threshold to improve churn detection recall and F1 score.

## Dataset Information

- Original records: 7,043
- Final cleaned records: 7,010
- Original features: 21
- Features after cleaning: 20
- Target variable: Churn

## Project Structure

```text
Customer_Churn_Prediction/
│
├── data/
├── notebooks/
├── models/
├── static/
├── templates/
├── app.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project

```bash
cd Customer_Churn_Prediction
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in browser

```text
http://127.0.0.1:5000
```

## Risk Classification

| Risk Level | Churn Probability |
|---|---|
| High | 70% and above |
| Medium | 40% to below 70% |
| Low | Below 40% |

## Business Benefits

- Identify customers at risk of leaving.
- Support proactive customer retention.
- Understand churn patterns and customer behavior.
- Help businesses develop targeted retention strategies.
- Export customer risk reports for further analysis.

## Important Notes

- Retention recommendations are generated using predefined business rules.
- Churn probabilities are model estimates, not guaranteed outcomes.
- The project uses historical customer data for demonstration and analysis.

## Author

Developed as a Machine Learning and Business Intelligence portfolio project.
