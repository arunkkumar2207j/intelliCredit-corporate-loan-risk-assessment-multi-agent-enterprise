import streamlit as st
import requests
import pandas as pd

# ---------- CONFIG ----------
BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="IntelliCredit AI",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 IntelliCredit – AI Loan Risk Decision System")
st.markdown("Enterprise Multi-Agent Credit Risk Assessment Platform")

# ---------- INPUT PANEL ----------
st.sidebar.header("Loan Application Input")

borrower_name = st.sidebar.text_input("Borrower Name")

loan_amount = st.sidebar.number_input(
    "Loan Amount",
    min_value=0.0,
    value=10000000.0
)

st.sidebar.subheader("Financial Data")

revenue = st.sidebar.number_input("Revenue", value=5000000.0)
debt = st.sidebar.number_input("Total Debt", value=2000000.0)
equity = st.sidebar.number_input("Equity", value=1000000.0)
interest_expenses = st.sidebar.number_input("Interest Expense", value=100000.0)
ebit = st.sidebar.number_input("EBIT", value=400000.0)
current_assets = st.sidebar.number_input("Current Assets", value=300000.0)
current_liabilities = st.sidebar.number_input("Current Liabilities", value=200000.0)

run_btn = st.sidebar.button("🚀 Assess Loan")

# ---------- MAIN PANEL ----------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Financial Snapshot")

    df = pd.DataFrame({
        "Metric": [
            "Revenue",
            "Debt",
            "Equity",
            "Interest Expenses",
            "EBIT",
            "Current Assets",
            "Current Liabilities"
        ],
        "Value": [
            revenue,
            debt,
            equity,
            interest_expenses,
            ebit,
            current_assets,
            current_liabilities
        ]
    })

    st.dataframe(df, use_container_width=True)

with col2:
    st.subheader("🧠 AI Decision Output")

    decision_placeholder = st.empty()
    risk_placeholder = st.empty()
    policy_placeholder = st.empty()
    explanation_placeholder = st.empty()

# ---------- API CALL ----------
if run_btn:

    payload = {
        "borrower_name": borrower_name,
        "loan_amount": loan_amount,
        "financial_data": {
            "revenue": revenue,
            "debt": debt,
            "equity": equity,
            "interest_expenses": interest_expenses,
            "ebit": ebit,
            "current_assets": current_assets,
            "current_liabilities": current_liabilities
        }
    }

    with st.spinner("AI agents analyzing loan risk..."):

        try:
            response = requests.post(
                f"{BACKEND_URL}/assess-loan",
                json=payload,
                timeout=120
            )

            result = response.json()

            decision_placeholder.success(
                f"Decision: {result.get('decision')}"
            )

            risk_placeholder.metric(
                label="Risk Score",
                value=result.get("risk_score")
            )

            policy_placeholder.info(
                f"Policy Analysis:\n{result.get('policy_analysis')}"
            )

            explanation_placeholder.write(
                f"Explanation:\n{result.get('decision_reason')}"
            )

        except Exception as e:
            st.error(f"Backend error: {e}")