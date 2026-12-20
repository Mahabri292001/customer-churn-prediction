
from flask import Flask, render_template, request, jsonify, Response
import pandas as pd
import joblib

app = Flask(__name__)

model = joblib.load("models/optimized_churn_model.pkl")

CHURN_THRESHOLD = 0.6

# Load cleaned dataset
data = pd.read_csv("data/cleaned_customer_churn.csv")


# DASHBOARD
@app.route("/")
def dashboard():
    return render_template("dashboard.html")


# DASHBOARD ANALYTICS API
@app.route("/api/dashboard-data")
def dashboard_data():

    total_customers = len(data)

    churned = int((data["Churn"] == "Yes").sum())
    retained = int((data["Churn"] == "No").sum())

    churn_rate = round((churned / total_customers) * 100, 2)

    contract_data = (
        data.groupby(["Contract", "Churn"])
        .size()
        .unstack(fill_value=0)
    )

    charges_data = data.groupby("Churn")["MonthlyCharges"].mean()

    data["TenureGroup"] = pd.cut(
        data["tenure"],
        bins=[-1, 12, 24, 48, 72, float("inf")],
        labels=["0-12", "13-24", "25-48", "49-72", "72+"]
    )

    tenure_data = (
        data.groupby(["TenureGroup", "Churn"], observed=False)
        .size()
        .unstack(fill_value=0)
    )

    result = {
        "total_customers": total_customers,
        "churned_customers": churned,
        "retained_customers": retained,
        "churn_rate": churn_rate,

        "churn_distribution": {
            "labels": ["Retained", "Churned"],
            "values": [retained, churned]
        },

        "contract_analysis": {
            "labels": contract_data.index.tolist(),
            "retained": contract_data["No"].tolist(),
            "churned": contract_data["Yes"].tolist()
        },

        "monthly_charges": {
            "labels": charges_data.index.tolist(),
            "values": charges_data.tolist()
        },

        "tenure_analysis": {
            "labels": tenure_data.index.astype(str).tolist(),
            "retained": tenure_data["No"].tolist(),
            "churned": tenure_data["Yes"].tolist()
        }
    }

    return jsonify(result)


# CUSTOMER PREDICTION
@app.route("/predict", methods=["GET", "POST"])
def predict():

    prediction = None
    probability = None

    if request.method == "POST":

        customer_data = {
            "gender": request.form["gender"],
            "SeniorCitizen": int(request.form["SeniorCitizen"]),
            "Partner": request.form["Partner"],
            "Dependents": request.form["Dependents"],
            "tenure": int(request.form["tenure"]),
            "PhoneService": request.form["PhoneService"],
            "MultipleLines": request.form["MultipleLines"],
            "InternetService": request.form["InternetService"],
            "OnlineSecurity": request.form["OnlineSecurity"],
            "OnlineBackup": request.form["OnlineBackup"],
            "DeviceProtection": request.form["DeviceProtection"],
            "TechSupport": request.form["TechSupport"],
            "StreamingTV": request.form["StreamingTV"],
            "StreamingMovies": request.form["StreamingMovies"],
            "Contract": request.form["Contract"],
            "PaperlessBilling": request.form["PaperlessBilling"],
            "PaymentMethod": request.form["PaymentMethod"],
            "MonthlyCharges": float(request.form["MonthlyCharges"]),
            "TotalCharges": float(request.form["TotalCharges"])
        }

        input_df = pd.DataFrame([customer_data])

        churn_probability = model.predict_proba(input_df)[0][1]

        probability = round(churn_probability * 100, 2)

        if churn_probability >= CHURN_THRESHOLD:
            prediction = "Customer Likely to Churn"
        else:
            prediction = "Customer Likely to Stay"

    return render_template(
        "index.html",
        prediction=prediction,
        probability=probability
    )


# CUSTOMER INTELLIGENCE API
@app.route("/api/customer-insights")
# CUSTOMER INTELLIGENCE API
@app.route("/api/customer-insights")
def customer_insights():

    search = request.args.get("search", "").strip().lower()
    contract = request.args.get("contract", "All")
    status = request.args.get("status", "All")

    page = request.args.get("page", 1, type=int)
    per_page = 10

    customers = data.copy()

    # Search filter
    if search:
        customers = customers[
            customers.astype(str).apply(
                lambda column: column.str.lower().str.contains(
                    search, na=False, regex=False
                )
            ).any(axis=1)
        ]

    # Contract filter
    if contract != "All":
        customers = customers[
            customers["Contract"] == contract
        ]

    # Historical status filter
    if status != "All":
        customers = customers[
            customers["Churn"] == status
        ]

    total_records = len(customers)

    total_pages = max(
        1,
        (total_records + per_page - 1) // per_page
    )

    page = max(1, min(page, total_pages))

    start = (page - 1) * per_page
    end = start + per_page

    page_customers = customers.iloc[start:end]

    records = []

    for index, row in page_customers.iterrows():

        input_df = pd.DataFrame([row.drop("Churn")])

        churn_probability = model.predict_proba(input_df)[0][1]
        probability = round(churn_probability * 100, 2)

        if probability >= 70:
            risk_level = "High"
        elif probability >= 40:
            risk_level = "Medium"
        else:
            risk_level = "Low"

        prediction = (
            "Likely to Churn"
            if churn_probability >= CHURN_THRESHOLD
            else "Likely to Stay"
        )

        records.append({
            "customer_ref": f"CUST-{index + 1:04d}",
            "tenure": int(row["tenure"]),
            "contract": row["Contract"],
            "monthly_charges": round(float(row["MonthlyCharges"]), 2),
            "total_charges": round(float(row["TotalCharges"]), 2),
            "historical_status": row["Churn"],
            "churn_probability": probability,
            "risk_level": risk_level,
            "prediction": prediction
        })

    return jsonify({
        "total_records": total_records,
        "displayed_records": len(records),
        "current_page": page,
        "total_pages": total_pages,
        "customers": records
    })

# COMPLETE CUSTOMER RISK SUMMARY API
@app.route("/api/risk-summary")
def risk_summary():

    customers = data.drop(columns=["Churn"])

    probabilities = model.predict_proba(customers)[:, 1]

    high_risk = int((probabilities >= 0.70).sum())

    medium_risk = int(
        ((probabilities >= 0.40) & (probabilities < 0.70)).sum()
    )

    low_risk = int((probabilities < 0.40).sum())

    return jsonify({
        "total_customers": len(customers),
        "high_risk": high_risk,
        "medium_risk": medium_risk,
        "low_risk": low_risk
    })
# TOP 10 HIGH-RISK CUSTOMERS API
@app.route("/api/top-risk-customers")
def top_risk_customers():

    customers = data.drop(columns=["Churn"])

    probabilities = model.predict_proba(customers)[:, 1]

    risk_data = data.copy()

    risk_data["Churn_Probability"] = probabilities * 100

    top_customers = risk_data.sort_values(
        by="Churn_Probability",
        ascending=False
    ).head(10)

    records = []

    for index, row in top_customers.iterrows():

        records.append({
            "customer_ref": f"CUST-{index + 1:04d}",
            "tenure": int(row["tenure"]),
            "contract": row["Contract"],
            "monthly_charges": round(float(row["MonthlyCharges"]), 2),
            "churn_probability": round(
                float(row["Churn_Probability"]), 2
            ),
            "historical_status": row["Churn"]
        })

    return jsonify({
        "total_records": len(records),
        "customers": records
    })
# AI RETENTION RECOMMENDATION API

@app.route("/api/retention-recommendations")
def retention_recommendations():

    customers = data.drop(columns=["Churn"])

    probabilities = model.predict_proba(customers)[:, 1]

    risk_data = data.copy()
    risk_data["Churn_Probability"] = probabilities * 100

    high_risk_customers = risk_data[
        risk_data["Churn_Probability"] >= 70
    ].sort_values(
        by="Churn_Probability",
        ascending=False
    ).head(10)

    records = []

    for index, row in high_risk_customers.iterrows():

        contract = row["Contract"]
        monthly_charges = float(row["MonthlyCharges"])
        tenure = int(row["tenure"])

        recommendations = []

        if contract == "Month-to-month":
            recommendations.append(
                "Offer a long-term contract discount."
            )

        if monthly_charges >= 80:
            recommendations.append(
                "Provide a personalized pricing offer."
            )

        if tenure <= 6:
            recommendations.append(
                "Provide onboarding support and engagement assistance."
            )

        if not recommendations:
            recommendations.append(
                "Provide personalized retention support."
            )

        records.append({
            "customer_ref": f"CUST-{index + 1:04d}",
            "churn_probability": round(
                float(row["Churn_Probability"]), 2
            ),
            "contract": contract,
            "monthly_charges": round(monthly_charges, 2),
            "recommendations": recommendations
        })

    return jsonify({
        "total_records": len(records),
        "customers": records
    })

# CUSTOMER RISK REPORT DOWNLOAD API

@app.route("/download/risk-report")
# CUSTOMER RISK REPORT DOWNLOAD API

@app.route("/download/risk-report")
# CUSTOMER RISK REPORT DOWNLOAD API

@app.route("/download/risk-report")

# CUSTOMER RISK REPORT DOWNLOAD API

@app.route("/download/risk-report")
def download_risk_report():

    customers = data.copy().reset_index(drop=True)
    input_data = customers.drop(columns=["Churn"]).copy()

    probabilities = model.predict_proba(input_data)[:, 1]

    customers["Churn_Probability"] = (probabilities * 100).round(2)

    customers["Risk_Level"] = customers["Churn_Probability"].apply(
        lambda x: "High" if x >= 70
        else "Medium" if x >= 40
        else "Low"
    )

    customers["AI_Prediction"] = customers["Churn_Probability"].apply(
        lambda x: "Likely to Churn"
        if x >= CHURN_THRESHOLD * 100
        else "Likely to Stay"
    )

    customers["Customer_Ref"] = [
        f"CUST-{i+1:04d}" for i in range(len(customers))
    ]

    def generate_recommendation(row):
        recommendations = []

        if row["Risk_Level"] == "High":

            if row["Contract"] == "Month-to-month":
                recommendations.append("Offer a long-term contract discount")

            if row["MonthlyCharges"] >= 80:
                recommendations.append("Provide a personalized pricing offer")

            if row["tenure"] <= 6:
                recommendations.append("Provide onboarding support")

            if not recommendations:
                recommendations.append("Provide personalized retention support")

            return " | ".join(recommendations)

        return "No immediate retention action required"

    customers["Retention_Recommendations"] = customers.apply(
        generate_recommendation,
        axis=1
    )

    report_columns = [
        "Customer_Ref",
        "tenure",
        "Contract",
        "MonthlyCharges",
        "TotalCharges",
        "Churn",
        "Churn_Probability",
        "Risk_Level",
        "AI_Prediction",
        "Retention_Recommendations"
    ]

    csv_data = customers[report_columns].to_csv(index=False)

    return Response(
        csv_data,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=Customer_Risk_Report.csv"
        }
)

# RETENTION RECOMMENDATIONS

def generate_recommendation(row):

    recommendations = []

    if row["Risk_Level"] == "High":

        if row["Contract"] == "Month-to-month":
            recommendations.append(
                "Offer a long-term contract discount"
            )

        if row["MonthlyCharges"] >= 80:
            recommendations.append(
                "Provide a personalized pricing offer"
            )

        if row["tenure"] <= 6:
            recommendations.append(
                "Provide onboarding support"
            )

        if not recommendations:
            recommendations.append(
                "Provide personalized retention support"
            )

        return " | ".join(recommendations)

    return "No immediate retention action required"



    # customers["Retention_Recommendations"] = customers.apply(
    #     generate_recommendation,
    #     axis=1
    # )

    # report_columns = [
    #     "Customer_Ref",
    #     "tenure",
    #     "Contract",
    #     "MonthlyCharges",
    #     "TotalCharges",
    #     "Churn",
    #     "Churn_Probability",
    #     "Risk_Level",
    #     "AI_Prediction",
    #     "Retention_Recommendations"
    # ]

    # csv_data = customers[report_columns].to_csv(index=False)

    # return Response(
    #     csv_data,
    #     mimetype="text/csv",
    #     headers={
    #         "Content-Disposition":
    #         "attachment; filename=Customer_Risk_Report.csv"
    #     }
    # )



if __name__ == "__main__":
    app.run(debug=True)
