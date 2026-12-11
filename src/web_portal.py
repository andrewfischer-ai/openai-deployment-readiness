import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

# Configure the web page
st.set_page_config(
    page_title="Northline AI Investment Assistant",
    page_icon="📊",
    layout="wide"
)

st.title("Northline AI Investment & Deployment Assistant")

st.caption(
    "Evaluate investment opportunities, financial returns, "
    "and organizational policy requirements."
)

# Authentication sidebar
st.sidebar.header("Authentication")

api_key = st.sidebar.text_input(
    "Application API Key",
    type="password"
)

headers = {"X-API-Key": api_key}

st.sidebar.info("Beginner prototype — fictional business data only.")

# Create application tabs
evaluate_tab, retrieve_tab = st.tabs([
    "Evaluate Investment",
    "Retrieve Business Case"
])

# INVESTMENT EVALUATION
with evaluate_tab:

    st.header("Investment Details")

    investment_name = st.text_input(
        "Investment Name",
        value="Financial Reporting Automation"
    )

    description = st.text_area(
        "Investment Description",
        value="Automate monthly financial reporting."
    )

    st.header("Financial Assumptions")

    col1, col2 = st.columns(2)

    with col1:

        monthly_hours = st.number_input(
            "Monthly Labor Hours",
            min_value=0.0,
            value=80.0
        )

        hourly_rate = st.number_input(
            "Fully Burdened Hourly Rate ($)",
            min_value=0.0,
            value=125.0
        )

        automation = st.slider(
            "Automation Percentage",
            min_value=0,
            max_value=100,
            value=60
        )

    with col2:

        implementation_cost = st.number_input(
            "Implementation Cost ($)",
            min_value=0.0,
            value=25000.0
        )

        annual_maintenance = st.number_input(
            "Annual Maintenance ($)",
            min_value=0.0,
            value=3000.0
        )

    if st.button("Evaluate Investment", type="primary"):

        if not api_key:
            st.warning("Enter your application API key.")

        else:

            payload = {
                "investment_name": investment_name,
                "description": description,
                "monthly_hours": monthly_hours,
                "hourly_rate": hourly_rate,
                "automation_percentage": automation / 100,
                "implementation_cost": implementation_cost,
                "annual_maintenance": annual_maintenance
            }

            try:

                with st.spinner("Evaluating investment..."):

                    response = requests.post(
                        f"{API_URL}/evaluate-investment",
                        headers=headers,
                        json=payload,
                        timeout=120
                    )

                if response.status_code == 200:

                    result = response.json()
                    financial = result["financial_results"]

                    st.success(
                        f"Business case saved. "
                        f"Record ID: {result['business_case_id']}"
                    )

                    st.header("Financial Results")

                    c1, c2, c3 = st.columns(3)

                    c1.metric(
                        "Annual Hours Saved",
                        f"{financial['annual_hours_saved']:,.0f}"
                    )

                    c2.metric(
                        "Annual Gross Value",
                        f"${financial['annual_gross_value']:,.2f}"
                    )

                    c3.metric(
                        "Annual Net Value",
                        f"${financial['annual_net_value']:,.2f}"
                    )

                    c4, c5 = st.columns(2)

                    c4.metric(
                        "First-Year Net Benefit",
                        f"${financial['first_year_net_benefit']:,.2f}"
                    )

                    payback = financial["payback_months"]

                    c5.metric(
                        "Payback Period",
                        f"{payback:.2f} months"
                        if payback is not None and payback >= 0
                        else "No payback"
                    )

                    st.header("AI Policy Guidance")

                    st.markdown(result["policy_guidance"])

                    st.header("Preliminary Approval Status")

                    if result["approval"]["approved"]:
                        st.info(
                            "Approval not required under "
                            "the prototype's threshold rule."
                        )
                    else:
                        st.warning("Pending Human Approval")

                else:
                    st.error(
                        f"Request unsuccessful: "
                        f"HTTP {response.status_code}"
                    )

            except requests.RequestException:
                st.error(
                    "Unable to complete the request. "
                    "Check that the backend is running."
                )

# BUSINESS CASE RETRIEVAL
with retrieve_tab:

    st.header("Retrieve Saved Business Case")

    case_id = st.number_input(
        "Business Case ID",
        min_value=1,
        step=1
    )

    if st.button("Retrieve Business Case"):

        if not api_key:
            st.warning("Enter your application API key.")

        else:

            try:

                response = requests.get(
                    f"{API_URL}/business-cases/{case_id}",
                    headers=headers,
                    timeout=30
                )

                if response.status_code == 200:
                    st.success("Business case retrieved.")
                    st.json(response.json())

                elif response.status_code == 404:
                    st.warning("Business case not found.")

                elif response.status_code == 401:
                    st.error("Authentication required or invalid key.")

                else:
                    st.error(
                        f"Request failed: HTTP {response.status_code}"
                    )

            except requests.RequestException:
                st.error("Unable to connect to the backend.")