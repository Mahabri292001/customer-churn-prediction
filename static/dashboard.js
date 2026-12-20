
async function loadDashboard() {

    try {

        const response = await fetch("/api/dashboard-data");

        if (!response.ok) {
            throw new Error("Dashboard data could not be loaded");
        }

        const data = await response.json();

        // UPDATE KPI CARDS
        document.getElementById("total-customers").textContent =
            data.total_customers.toLocaleString();

        document.getElementById("churned-customers").textContent =
            data.churned_customers.toLocaleString();

        document.getElementById("churn-rate").textContent =
            data.churn_rate + "%";

        document.getElementById("retained-customers").textContent =
            data.retained_customers.toLocaleString();


        // COMMON CHART SETTINGS
        const commonLayout = {
            paper_bgcolor: "rgba(0,0,0,0)",
            plot_bgcolor: "rgba(0,0,0,0)",
            font: {
                color: "#94A3B8",
                family: "Inter, sans-serif"
            },
            margin: { t: 20, r: 20, b: 50, l: 45 },
            autosize: true
        };

        const config = {
            responsive: true,
            displayModeBar: false
        };


        // 1. CHURN DISTRIBUTION
        Plotly.newPlot(
            "churn-chart",
            [{
                labels: data.churn_distribution.labels,
                values: data.churn_distribution.values,
                type: "pie",
                hole: 0.68,
                marker: {
                    colors: ["#22D3EE", "#F43F5E"]
                },
                textinfo: "label+percent",
                hovertemplate: "%{label}: %{value}<extra></extra>"
            }],
            {
                ...commonLayout,
                showlegend: true,
                legend: {
                    orientation: "h",
                    y: -0.15
                }
            },
            config
        );


        // 2. CONTRACT ANALYSIS
        Plotly.newPlot(
            "contract-chart",
            [
                {
                    x: data.contract_analysis.labels,
                    y: data.contract_analysis.retained,
                    name: "Retained",
                    type: "bar",
                    marker: { color: "#22D3EE" }
                },
                {
                    x: data.contract_analysis.labels,
                    y: data.contract_analysis.churned,
                    name: "Churned",
                    type: "bar",
                    marker: { color: "#F43F5E" }
                }
            ],
            {
                ...commonLayout,
                barmode: "group",
                legend: { orientation: "h", y: 1.15 }
            },
            config
        );


        // 3. MONTHLY CHARGES
        Plotly.newPlot(
            "charges-chart",
            [{
                x: data.monthly_charges.labels,
                y: data.monthly_charges.values,
                type: "bar",
                marker: {
                    color: ["#22D3EE", "#8B5CF6"]
                },
                text: data.monthly_charges.values.map(
                    value => "$" + value.toFixed(2)
                ),
                textposition: "outside",
                hovertemplate: "%{x}: $%{y:.2f}<extra></extra>"
            }],
            {
                ...commonLayout,
                yaxis: { title: "Average Monthly Charges ($)" }
            },
            config
        );


        // 4. TENURE ANALYSIS
        Plotly.newPlot(
            "tenure-chart",
            [
                {
                    x: data.tenure_analysis.labels,
                    y: data.tenure_analysis.retained,
                    name: "Retained",
                    type: "bar",
                    marker: { color: "#22D3EE" }
                },
                {
                    x: data.tenure_analysis.labels,
                    y: data.tenure_analysis.churned,
                    name: "Churned",
                    type: "bar",
                    marker: { color: "#F43F5E" }
                }
            ],
            {
                ...commonLayout,
                barmode: "stack",
                legend: { orientation: "h", y: 1.15 },
                xaxis: { title: "Customer Tenure (Months)" }
            },
            config
        );


        // 5. CONTRACT-WISE CHURN RISK
        const contractRates = data.contract_analysis.labels.map(
            (contract, index) => {

                const churned = data.contract_analysis.churned[index];
                const retained = data.contract_analysis.retained[index];
                const total = churned + retained;

                return total > 0
                    ? (churned / total) * 100
                    : 0;
            }
        );

        Plotly.newPlot(
            "risk-chart",
            [{
                x: contractRates,
                y: data.contract_analysis.labels,
                type: "bar",
                orientation: "h",
                marker: {
                    color: contractRates.map(
                        value => value >= 40 ? "#F43F5E" : "#8B5CF6"
                    )
                },
                text: contractRates.map(
                    value => value.toFixed(1) + "%"
                ),
                textposition: "outside",
                hovertemplate: "%{y}: %{x:.2f}% churn<extra></extra>"
            }],
            {
                ...commonLayout,
                margin: { t: 15, r: 45, b: 35, l: 110 },
                xaxis: {
                    title: "Historical Churn Rate (%)",
                    range: [0, 100]
                }
            },
            config
        );


    } catch (error) {

        console.error("Dashboard Error:", error);

        document.querySelector(".page-subtitle").textContent =
            "Unable to load dashboard data. Check the application server.";

    }

}


// LOAD DASHBOARD
document.addEventListener("DOMContentLoaded", loadDashboard);




// CUSTOMER RISK INTELLIGENCE

let allCustomers = [];
let currentPage = 1;
let totalPages = 1;

async function loadCustomerInsights(page = 1) {

    const search = document.getElementById("customer-search").value;
    const contract = document.getElementById("contract-filter").value;
    const status = document.getElementById("status-filter").value;

    try {

        const response = await fetch(
            `/api/customer-insights?search=${encodeURIComponent(search)}&contract=${encodeURIComponent(contract)}&status=${encodeURIComponent(status)}&page=${page}`
        );

        const result = await response.json();

        allCustomers = result.customers;
        currentPage = result.current_page;
        totalPages = result.total_pages;

        document.getElementById("customer-count").textContent =
            `Showing ${result.displayed_records} of ${result.total_records} customers`;

        displayCustomerPage();

    } catch (error) {
        console.error("Customer Insights Error:", error);
    }
}


// DISPLAY CURRENT PAGE


function displayCustomerPage() {

    const tableBody = document.getElementById("customer-table-body");

    tableBody.innerHTML = "";

    allCustomers.forEach(customer => {

        const row = document.createElement("tr");

        let statusClass =
            customer.historical_status === "Yes" ? "high-risk" : "low-risk";

        let riskClass =
            customer.risk_level.toLowerCase() + "-risk";

        row.innerHTML = `
            <td>${customer.customer_ref}</td>
            <td>${customer.tenure} Months</td>
            <td>${customer.contract}</td>
            <td>₹${customer.monthly_charges}</td>
            <td>₹${customer.total_charges}</td>
            <td>
                <span class="risk-badge ${statusClass}">
                    ${customer.historical_status === "Yes" ? "Churned" : "Retained"}
                </span>
            </td>
            <td>${customer.churn_probability}%</td>
            <td>
                <span class="risk-badge ${riskClass}">
                    ${customer.risk_level}
                </span>
            </td>
            <td>${customer.prediction}</td>
        `;

        tableBody.appendChild(row);

    });

    document.getElementById("current-page").textContent =
        `Page ${currentPage} of ${totalPages}`;

    document.getElementById("pagination-info").textContent =
        `Showing ${(currentPage - 1) * 10 + 1} to ${(currentPage - 1) * 10 + allCustomers.length} customers`;

    document.getElementById("prev-page").disabled = currentPage <= 1;
    document.getElementById("next-page").disabled = currentPage >= totalPages;
}



// PREVIOUS PAGE

document.getElementById("prev-page").addEventListener("click", () => {
    if (currentPage > 1) {
        loadCustomerInsights(currentPage - 1);
    }
});

document.getElementById("next-page").addEventListener("click", () => {
    if (currentPage < totalPages) {
        loadCustomerInsights(currentPage + 1);
    }
});


// SEARCH AND FILTER EVENTS

document.getElementById("customer-search")
    .addEventListener("input", loadCustomerInsights);

document.getElementById("contract-filter")
    .addEventListener("change", loadCustomerInsights);

document.getElementById("status-filter")
    .addEventListener("change", loadCustomerInsights);


// INITIAL LOAD

loadCustomerInsights();



// SEARCH AND FILTER EVENTS

document.getElementById("customer-search")
    .addEventListener("input", loadCustomerInsights);

document.getElementById("contract-filter")
    .addEventListener("change", loadCustomerInsights);

document.getElementById("status-filter")
    .addEventListener("change", loadCustomerInsights);


// INITIAL LOAD

loadCustomerInsights();

// RISK SUMMARY CARDS

// RISK SUMMARY CARDS

async function loadRiskSummary() {

    try {

        const response = await fetch("/api/risk-summary");
        const result = await response.json();

        document.getElementById("high-risk-count").textContent =
            result.high_risk.toLocaleString();

        document.getElementById("medium-risk-count").textContent =
            result.medium_risk.toLocaleString();

        document.getElementById("low-risk-count").textContent =
            result.low_risk.toLocaleString();

        console.log("Total Customers:", result.total_customers);
        console.log("Risk Summary:", result);

    } catch (error) {

        console.error("Risk Summary Error:", error);

    }
}

loadRiskSummary();

// AI RISK DISTRIBUTION CHART

async function loadAIRiskDistribution() {

    try {

        const response = await fetch("/api/risk-summary");
        const result = await response.json();

        const riskData = [{
            values: [
                result.high_risk,
                result.medium_risk,
                result.low_risk
            ],

            labels: [
                "High Risk",
                "Medium Risk",
                "Low Risk"
            ],

            type: "pie",
            hole: 0.65,

            marker: {
                colors: ["#F43F5E", "#F59E0B", "#10B981"]
            },

            textinfo: "label+percent",
            hoverinfo: "label+value+percent"
        }];

        const layout = {
            title: {
                text: "AI Customer Risk Distribution",
                font: {
                    color: "#F8FAFC",
                    size: 16
                }
            },

            paper_bgcolor: "transparent",
            plot_bgcolor: "transparent",

            font: {
                color: "#94A3B8"
            },

            showlegend: true,

            legend: {
                orientation: "h",
                y: -0.15
            },

            margin: {
                t: 60,
                b: 40,
                l: 20,
                r: 20
            }
        };

        Plotly.newPlot(
            "ai-risk-distribution-chart",
            riskData,
            layout,
            { responsive: true }
        );

    } catch (error) {

        console.error("AI Risk Chart Error:", error);

    }
}

loadAIRiskDistribution();

// TOP 10 HIGH-RISK CUSTOMERS

async function loadTopRiskCustomers() {

    try {

        const response = await fetch("/api/top-risk-customers");
        const result = await response.json();

        const tableBody = document.getElementById("top-risk-table-body");

        tableBody.innerHTML = "";

        result.customers.forEach(customer => {

            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${customer.customer_ref}</td>
                <td>${customer.tenure} Months</td>
                <td>${customer.contract}</td>
                <td>₹${customer.monthly_charges}</td>
                <td>
                    <span class="risk-badge high-risk">
                        ${customer.churn_probability}%
                    </span>
                </td>
                <td>
                    ${customer.historical_status === "Yes" ? "Churned" : "Retained"}
                </td>
            `;

            tableBody.appendChild(row);

        });

    } catch (error) {

        console.error("Top Risk Customers Error:", error);

    }
}

loadTopRiskCustomers();

// AI RETENTION RECOMMENDATIONS

async function loadRetentionRecommendations() {

    try {

        const response = await fetch("/api/retention-recommendations");
        const result = await response.json();

        const tableBody = document.getElementById("retention-table-body");

        tableBody.innerHTML = "";

        result.customers.forEach(customer => {

            const row = document.createElement("tr");

            const actions = customer.recommendations
                .map(action => `<div class="recommendation-item">✧ ${action}</div>`)
                .join("");

            row.innerHTML = `
                <td>${customer.customer_ref}</td>
                <td>
                    <span class="risk-badge high-risk">
                        ${customer.churn_probability}%
                    </span>
                </td>
                <td>${customer.contract}</td>
                <td>₹${customer.monthly_charges}</td>
                <td>${actions}</td>
            `;

            tableBody.appendChild(row);

        });

    } catch (error) {

        console.error("Retention Recommendations Error:", error);

    }
}

loadRetentionRecommendations();