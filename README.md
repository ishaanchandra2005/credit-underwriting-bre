Credit Underwriting BRE

MSME Credit Decisioning & Eligibility Engine

A rule-based Credit Underwriting Business Rules Engine (BRE) built with Python and Streamlit for evaluating MSME loan applications and determining eligibility, maximum eligible amount, and approval/rejection reasons.

⸻

Overview

The Credit Underwriting BRE automates key parts of the MSME credit underwriting process using a deterministic, rule-based decision engine.

The system accepts applicant, business, financial-document, banking, and product-specific information and evaluates the application through a sequence of underwriting rules.

The engine produces:

* Approval / Rejection decision
* Final eligible loan amount
* Eligibility basis
* Matched underwriting rules
* Rule execution order
* Step-by-step calculation details
* Rejection reason

The project provides a Streamlit interface for interacting with the underwriting engine.

⸻

Key Features

* Rule-based credit decisioning
* MSME loan eligibility evaluation
* Product-specific underwriting
* CIBIL score checks
* Age eligibility checks
* Business vintage validation
* DPD checks
* Write-off/settlement checks
* Income-status validation
* ITR-based eligibility
* GSTR-based eligibility
* Average Bank Balance (ABB)-based eligibility
* Product-specific LTV calculations
* Income-based eligibility limits
* Loan-cap enforcement
* Requested-loan amount constraint
* Explainable decision output
* Step-by-step calculation trace

⸻

Supported Products

The engine currently supports four product types:

Product	Description
LAE - Non-Loan	Loan Against Equipment – Non-Loan
LAE - Loan	Loan Against Equipment – Loan
LAS - Existing	Loan Against Stock – Existing Stock
LAS - New	Loan Against Stock – New Stock

The product determines which LTV calculation is applied by the engine.

⸻

System Architecture

                    ┌──────────────────────┐
                    │   Streamlit UI       │
                    │       app.py         │
                    └──────────┬───────────┘
                               │
                               │ Application Data
                               ▼
                    ┌──────────────────────┐
                    │   Credit Underwriting│
                    │        BRE           │
                    │       bre.py         │
                    └──────────┬───────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
              ▼                ▼                ▼
       Eligibility        Risk Rules       LTV / Income
       Calculation        & Validation      Calculation
              │                │                │
              └────────────────┼────────────────┘
                               ▼
                    ┌──────────────────────┐
                    │ Final Decision        │
                    │                      │
                    │ APPROVED / REJECTED  │
                    └──────────┬───────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │ Explainable Output   │
                    │                      │
                    │ • Decision           │
                    │ • Eligibility Amount │
                    │ • Matched Rules      │
                    │ • Calculations       │
                    │ • Rejection Reason   │
                    └──────────────────────┘

⸻

Project Structure

credit-underwriting-bre/
│
├── app.py
├── bre.py
├── requirements.txt
└── README.md

app.py

Streamlit application responsible for:

* Collecting applicant information
* Collecting financial information
* Collecting product-specific information
* Building the application payload
* Calling the BRE
* Displaying the underwriting decision
* Displaying eligibility amount
* Displaying matched rules
* Displaying calculation steps
* Displaying rejection reasons

bre.py

Contains the core underwriting Business Rules Engine.

It implements:

* Eligibility calculations
* LTV calculations
* Income-based eligibility
* Eligibility-basis selection
* Sequential underwriting rules
* Final loan amount calculation
* Decision generation
* Explainability information

requirements.txt

Contains the project dependency:

streamlit

⸻

Underwriting Decision Flow

The engine follows a sequential decisioning process.

Application Received
        │
        ▼
Product Validation
        │
        ▼
Age Check
        │
        ▼
Business Vintage Check
        │
        ▼
CIBIL Check
        │
        ▼
DPD Check
        │
        ▼
Write-off Check
        │
        ▼
Income Status Check
        │
        ▼
Select Financial Eligibility Basis
        │
        ├──── ITR
        │
        ├──── GSTR
        │
        └──── ABB
        │
        ▼
Calculate LTV Limit
        │
        ▼
Calculate Income Limit
        │
        ▼
Apply Loan Cap
        │
        ▼
Apply Requested Amount
        │
        ▼
Final Eligible Amount
        │
        ▼
      APPROVED

If a mandatory underwriting rule fails, the engine immediately returns a rejection decision with the corresponding reason.

⸻

Underwriting Rules

The BRE performs several sequential checks before calculating eligibility.

1. Product Validation

The application must contain one of the supported products:

ALLOWED_PRODUCTS = {
    "LAE - Non-Loan",
    "LAE - Loan",
    "LAS - Existing",
    "LAS - New"
}

An invalid product type results in rejection.

⸻

2. Age Check

The applicant must be between 21 and 60 years.

if not (21 <= app["age"] <= 60):
    results["decision"] = "REJECTED"
    results["rejection_reason"] = f"Age ({app['age']}) not within range"
    return results

⸻

3. Business Vintage Check

The business must have at least 6 months of vintage.

if app["business_vintage_months"] < 6:
    results["decision"] = "REJECTED"
    results["rejection_reason"] = "Business vintage < 6 months"
    return results

⸻

4. CIBIL Check

The minimum CIBIL score enforced by the current rules is 600.

if app["cibil_score"] < 600:
    results["decision"] = "REJECTED"
    results["rejection_reason"] = "CIBIL < 600"
    return results

⸻

5. DPD Check

Applications with DPD greater than 30 days are rejected.

if app["dpd_days"] > 30:
    results["decision"] = "REJECTED"
    results["rejection_reason"] = "DPD > 30"
    return results

⸻

6. Write-off Check

Applications with a write-off/settlement status are rejected.

if app["writeoff_settlement_status"]:
    results["decision"] = "REJECTED"
    results["rejection_reason"] = "Writeoff found"
    return results

⸻

7. Income Status Check

An application marked as having inactive/dead income is rejected.

if app["income_dead"]:
    results["decision"] = "REJECTED"
    results["rejection_reason"] = "Income marked dead"
    return results

⸻

Eligibility Calculation

Once the applicant passes the initial underwriting rules, the engine determines the financial basis used for calculating eligibility.

The priority is:

ITR → GSTR → ABB

ITR-Based Eligibility

If ITR is available:

Eligibility = ITR Annual Value × 30%

Implementation:

def eligible_from_itr(app):
    calc = app["itr_annual_value"] * 0.30
    return calc, [
        f"eligibility_from_itr = {app['itr_annual_value']:,} * 0.30 = ₹{calc:,.0f}"
    ]

⸻

GSTR-Based Eligibility

If ITR is unavailable but GSTR is available:

Eligibility = GSTR Annual Turnover × 25%

Implementation:

def eligible_from_gstr(app):
    calc = app["gstr_annual_turnover"] * 0.25
    return calc, [
        f"eligibility_from_gstr = {app['gstr_annual_turnover']:,} * 0.25 = ₹{calc:,.0f}"
    ]

⸻

ABB-Based Eligibility

If neither ITR nor GSTR is available, the engine can use Average Bank Balance.

Eligibility = Average Bank Balance × 12 × 20%

Implementation:

def eligible_from_abb(app):
    calc = app["average_bank_balance"] * 12 * 0.20
    return calc, [
        f"eligibility_from_abb = {app['average_bank_balance']:,} * 12 * 0.20 = ₹{calc:,.0f}"
    ]

⸻

Eligibility Basis Priority

The engine explicitly implements the following hierarchy:

def select_eligibility_basis(app):
    if app["itr_available"]:
        amt, steps = eligible_from_itr(app)
        return "ITR", amt, steps
    if app["gstr_available"]:
        amt, steps = eligible_from_gstr(app)
        return "GSTR", amt, steps
    if app["average_bank_balance"] > 0:
        amt, steps = eligible_from_abb(app)
        return "ABB", amt, steps
    return None, 0, ["No financial eligibility available"]

This makes the financial eligibility calculation deterministic and explainable.

⸻

LTV Calculation

The LTV limit depends on the selected product.

LAE - Non-Loan

LTV Limit =
Working Capital Requirement × LTV Break Percentage

LAE - Loan

LTV Limit =
Equipment Value × Equipment LTV Percentage

LAS - Existing

LTV Limit =
Existing Stock Value × LTV Break Percentage

LAS - New

LTV Limit =
New Stock Value × LTV Break Percentage

The implementation calculates the applicable limit based on product_type.

⸻

Income-Based Limit

The engine also calculates an income-based eligibility limit:

Income Limit =
Average Monthly Credits × 50%

Implementation:

def eligible_by_income(app):
    calc = app["avg_monthly_credits"] * 0.50
    return calc, [
        f"max_eligible_by_income = "
        f"{app['avg_monthly_credits']:,} * 0.50 = ₹{calc:,.0f}"
    ]

⸻

Final Eligibility Amount

The final eligible loan amount is constrained by multiple independent limits.

The engine calculates:

Final Eligibility =
MIN(
    Document Eligibility,
    LTV Limit,
    Income Limit,
    Loan Cap,
    Requested Loan Amount
)

In code:

final_amt = min(
    amount,
    ltv,
    income_limit,
    loan_cap,
    requested
)
results["final_eligibility_amount"] = final_amt

This ensures that approval cannot exceed any of the applicable underwriting constraints.

⸻

Explainability

A major feature of the BRE is that it does not simply return APPROVED or REJECTED.

The result contains:

results = {
    "decision": None,
    "eligibility_basis": None,
    "final_eligibility_amount": 0,
    "rejection_reason": None,
    "matched_rules": [],
    "rule_execution_order": [],
    "calculation_steps": []
}

This allows the application to expose:

* Which rules were evaluated
* Which rules passed
* Which rule caused rejection
* Which financial document was used
* How eligibility was calculated
* Which constraints determined the final amount

This makes the decisioning process more transparent and easier to audit.

⸻

Streamlit Interface

The project includes an interactive Streamlit UI.

The interface accepts information such as:

* Product type
* Age
* CIBIL score
* Business vintage
* DPD
* Requested loan amount
* ITR availability/value
* GSTR availability/turnover
* Average bank balance
* Average monthly credits
* Loan cap
* Product-specific asset/stock values
* LTV percentages

The application then invokes:

result = run_bre(application)

and displays the underwriting outcome.

The UI provides separate sections for:

* Underwriting Decision
* Eligibility Amount
* Eligibility Basis
* Rejection Reason
* Matched Rules
* Rule Execution Order
* Calculation Steps

⸻

Example Decision

Consider an application with:

Product Type: LAE - Non-Loan
Age: 35
CIBIL: 750
Business Vintage: 24 months
DPD: 0
ITR Available: Yes
ITR Annual Value: ₹12,00,000
Working Capital Requirement: ₹10,00,000
LTV Break: 70%
Average Monthly Credits: ₹2,00,000
Loan Cap: ₹5,00,000
Requested Loan: ₹4,00,000

The engine calculates:

ITR Eligibility
= ₹12,00,000 × 30%
= ₹3,60,000
LTV Limit
= ₹10,00,000 × 70%
= ₹7,00,000
Income Limit
= ₹2,00,000 × 50%
= ₹1,00,000

Therefore:

Final Eligibility
= MIN(
    ₹3,60,000,
    ₹7,00,000,
    ₹1,00,000,
    ₹5,00,000,
    ₹4,00,000
  )
= ₹1,00,000

The application is approved with an eligibility amount of ₹1,00,000, because the income-based limit is the binding constraint.

⸻

Installation

Clone the repository:

git clone https://github.com/ishaanchandra2005/credit-underwriting-bre.git
cd credit-underwriting-bre

Install dependencies:

pip install -r requirements.txt

⸻

Running the Application

Start the Streamlit application:

streamlit run app.py

Streamlit will launch the application in your browser.

⸻

Usage

1. Select the loan product.
2. Enter applicant details.
3. Enter credit information.
4. Enter business information.
5. Provide available financial-document information.
6. Enter banking information.
7. Enter product-specific collateral/asset information.
8. Click Evaluate.
9. Review the underwriting decision.
10. Inspect the eligibility amount and calculation steps.
11. Review matched rules and rejection reasons if applicable.

⸻

Technology Stack

Technology	Purpose
Python	Core implementation and decision engine
Streamlit	Interactive underwriting interface

The repository currently has a lightweight dependency footprint, with Streamlit specified in requirements.txt. (GitHub)

⸻

Design Principles

Deterministic Decisioning

The same application inputs produce the same decision.

Rule-Based Underwriting

The engine uses explicit business rules rather than a black-box predictive model.

Explainability

The system records matched rules, execution order, rejection reasons, and calculation steps.

Product-Specific Logic

Different loan products can use different LTV calculations.

Multiple Eligibility Sources

Financial eligibility can be derived from ITR, GSTR, or ABB based on a defined priority.

Constraint-Based Eligibility

The final amount is bounded by multiple underwriting constraints rather than a single calculation.

⸻

Limitations & Future Improvements

Potential extensions include:

* REST API layer for integration with lending platforms
* Database persistence for applications and decisions
* Authentication and authorization
* Rule configuration outside the Python source code
* Rule versioning
* Automated test suite
* Decision audit trail
* Underwriting analytics dashboard
* Model-assisted risk scoring
* Monitoring and reporting
* Production-grade logging
* Containerized deployment
* Integration with external credit bureau and financial-data providers

These are potential future enhancements and are not represented as currently implemented functionality.

⸻

Project Architecture at a Glance

                    CREDIT APPLICATION
                            │
                            ▼
                  ┌───────────────────┐
                  │   Streamlit UI    │
                  │      app.py       │
                  └─────────┬─────────┘
                            │
                            ▼
                  ┌───────────────────┐
                  │     run_bre()     │
                  │      bre.py       │
                  └─────────┬─────────┘
                            │
              ┌─────────────┴─────────────┐
              │                           │
              ▼                           ▼
       Underwriting Rules         Financial Eligibility
              │                           │
       ┌──────┼──────┐            ┌───────┼───────┐
       │      │      │            │       │       │
      Age   CIBIL   DPD          ITR     GSTR    ABB
       │      │      │            │       │       │
       └──────┼──────┘            └───────┼───────┘
              │                           │
              └─────────────┬─────────────┘
                            ▼
                    LTV / Income Limits
                            │
                            ▼
                     Loan Cap / Request
                            │
                            ▼
                  ┌───────────────────┐
                  │ Final Eligibility │
                  └─────────┬─────────┘
                            │
                            ▼
                  APPROVED / REJECTED
                            │
                            ▼
                 Explainable Decision

⸻

Conclusion

The Credit Underwriting BRE demonstrates how a rule-based Business Rules Engine can automate a structured MSME credit underwriting workflow.

The project combines a lightweight Streamlit interface with a Python decision engine to evaluate applicant risk characteristics, determine financial eligibility, apply product-specific LTV constraints, enforce income and loan limits, and produce an explainable underwriting decision.

The architecture separates the user-facing application from the core decisioning logic, making the system straightforward to understand and extend.

⸻

Author

Ishaan Chandra

GitHub:
https://github.com/ishaanchandra2005

⸻

License

This project is intended as a technical/project demonstration of a rule-based credit underwriting engine.
