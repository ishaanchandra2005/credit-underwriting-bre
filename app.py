import streamlit as st
from bre import run_bre

# -------------------------
# PAGE CONFIG
# -------------------------

st.set_page_config(page_title="Credit Underwriting BRE")

st.title("Credit Underwriting BRE")

# -------------------------
# USER INPUTS
# -------------------------

product_type = st.selectbox(
    "Product Type",
    [
        "LAE - Non-Loan",
        "LAE - Loan",
        "LAS - Existing",
        "LAS - New"
    ]
)

age = st.number_input(
    "Age",
    min_value=18,
    max_value=100,
    value=25
)

cibil = st.number_input(
    "CIBIL Score",
    min_value=300,
    max_value=900,
    value=750
)

business_vintage = st.number_input(
    "Business Vintage (months)",
    min_value=0,
    value=12
)

dpd_days = st.number_input(
    "DPD Days",
    min_value=0,
    value=0
)

requested_loan_amount = st.number_input(
    "Requested Loan Amount",
    min_value=0,
    value=400000
)

itr_available = st.checkbox(
    "ITR Available",
    value=True
)

itr_annual_value = st.number_input(
    "ITR Annual Value",
    min_value=0,
    value=1200000
)

gstr_available = st.checkbox(
    "GSTR Available",
    value=False
)

gstr_annual_turnover = st.number_input(
    "GSTR Annual Turnover",
    min_value=0,
    value=0
)

average_bank_balance = st.number_input(
    "Average Bank Balance",
    min_value=0,
    value=50000
)

avg_monthly_credits = st.number_input(
    "Average Monthly Credits",
    min_value=0,
    value=200000
)

loan_cap_amount = st.number_input(
    "Loan Cap Amount",
    min_value=0,
    value=500000
)

# -------------------------
# PRODUCT-SPECIFIC INPUTS
# -------------------------

working_capital_requirement = 0
equipment_value = 0
existing_stock_value = 0
new_stock_value = 0

ltv_break_percentage = st.number_input(
    "LTV Break Percentage",
    min_value=0,
    max_value=100,
    value=70
)

ltv_equipment_percentage = st.number_input(
    "LTV Equipment Percentage",
    min_value=0,
    max_value=100,
    value=75
)

if product_type == "LAE - Non-Loan":

    working_capital_requirement = st.number_input(
        "Working Capital Requirement",
        min_value=0,
        value=1000000
    )

elif product_type == "LAE - Loan":

    equipment_value = st.number_input(
        "Equipment Value",
        min_value=0,
        value=1000000
    )

elif product_type == "LAS - Existing":

    existing_stock_value = st.number_input(
        "Existing Stock Value",
        min_value=0,
        value=1000000
    )

elif product_type == "LAS - New":

    new_stock_value = st.number_input(
        "New Stock Value",
        min_value=0,
        value=1000000
    )

# -------------------------
# EVALUATE BUTTON
# -------------------------

if st.button("Evaluate"):

    application = {
        "application_data": {

            "product_type": product_type,
            "age": age,
            "business_vintage_months": business_vintage,
            "cibil_score": cibil,
            "dpd_days": dpd_days,

            "writeoff_settlement_status": False,
            "income_dead": False,

            "itr_available": itr_available,
            "itr_annual_value": itr_annual_value,

            "gstr_available": gstr_available,
            "gstr_annual_turnover": gstr_annual_turnover,

            "average_bank_balance": average_bank_balance,

            "working_capital_requirement": working_capital_requirement,
            "equipment_value": equipment_value,
            "existing_stock_value": existing_stock_value,
            "new_stock_value": new_stock_value,

            "ltv_break_percentage": ltv_break_percentage,
            "ltv_equipment_percentage": ltv_equipment_percentage,

            "avg_monthly_credits": avg_monthly_credits,

            "loan_cap_amount": loan_cap_amount,
            "requested_loan_amount": requested_loan_amount
        }
    }

    result = run_bre(application)

    # -------------------------
    # OUTPUT
    # -------------------------

    st.subheader("Underwriting Decision")

    # Decision Box
    if result["decision"] == "APPROVED":
        st.success("APPROVED")
    else:
        st.error("REJECTED")

    # Metrics
    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Eligibility Amount",
            f"₹{result['final_eligibility_amount']:,.0f}"
        )

    with col2:
        st.metric(
            "Eligibility Basis",
            str(result["eligibility_basis"])
        )

    # Rejection Reason
    if result["rejection_reason"]:
        st.write("### Rejection Reason")
        st.error(result["rejection_reason"])

    # Matched Rules
    with st.expander("Matched Rules"):

        for rule in result["matched_rules"]:
            st.success(rule)

    # Rule Execution Order
    with st.expander("Rule Execution Order"):

        for rule in result["rule_execution_order"]:
            st.write(rule)

    # Calculation Steps
    with st.expander("Calculation Steps"):

        for step in result["calculation_steps"]:
            st.info(step)