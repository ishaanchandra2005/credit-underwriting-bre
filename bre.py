#calculation
import json


def eligible_from_itr(app):
    calc = app["itr_annual_value"] * 0.30
    return calc, [
        f"eligibility_from_itr = {app['itr_annual_value']:,} * 0.30 = ₹{calc:,.0f}"
    ]

def eligible_from_gstr(app):
    calc = app["gstr_annual_turnover"] * 0.25
    return calc, [
        f"eligibility_from_gstr = {app['gstr_annual_turnover']:,} * 0.25 = ₹{calc:,.0f}"
    ]

def eligible_from_abb(app):
    calc = app["average_bank_balance"] * 12 * 0.20
    return calc, [
        f"eligibility_from_abb = {app['average_bank_balance']:,} * 12 * 0.20 = ₹{calc:,.0f}"
    ]


def calculate_ltv_limit(app):
    p = app["product_type"]

    if p == "LAE - Non-Loan":
        wc = app.get("working_capital_requirement")
        if not wc or wc <= 0:
            return 0, ["LTV failed: working_capital_requirement missing or zero"]
        calc = wc * (app["ltv_break_percentage"] / 100)
        return calc, [
            f"ltv_non_loan = {wc:,} * ({app['ltv_break_percentage']} / 100) = ₹{calc:,.0f}"
        ]

    if p == "LAE - Loan":
        calc = app["equipment_value"] * (app["ltv_equipment_percentage"]/100)
        return calc, [
            f"equipment_ltv_limit = {app['equipment_value']:,} * {app['ltv_equipment_percentage']}% = ₹{calc:,.0f}"
        ]

    if p == "LAS - Existing":
          stock = app.get("existing_stock_value")

          if not stock or stock <= 0:
              return 0, ["LTV failed: existing_stock_value missing or zero"]

          calc = stock * (app["ltv_break_percentage"] / 100)
          return calc, [
              f"ltv_existing_stock = {stock:,} * ({app['ltv_break_percentage']} / 100) = ₹{calc:,.0f}"
          ]

    if p == "LAS - New":
        calc = app["new_stock_value"] * (app["ltv_break_percentage"]/100)
        return calc, [
            f"ltv_new_stock = {app['new_stock_value']:,} * ({app['ltv_break_percentage']} / 100) = ₹{calc:,.0f}"
        ]

    return 0, ["No LTV applicable"]


def eligible_by_income(app):
    calc = app["avg_monthly_credits"] * 0.50
    return calc, [
        f"max_eligible_by_income = {app['avg_monthly_credits']:,} * 0.50 = ₹{calc:,.0f}"
    ]




#PRIORITY SELECTOR (ITR → GSTR → ABB)
def select_eligibility_basis(app):
    # Priority 1: ITR
    if app["itr_available"]:
        amt, steps = eligible_from_itr(app)
        return "ITR", amt, steps

    if app["gstr_available"]:
        amt, steps = eligible_from_gstr(app)
        return "GSTR", amt, steps

    # Priority 3: ABB
    if app["average_bank_balance"] > 0:
        amt, steps = eligible_from_abb(app)
        return "ABB", amt, steps

    return None, 0, ["No financial eligibility available"]






#evading the priority
def compute_final_amount_for_basis(app, basis):
    if basis == "ITR":
        base_amt, _ = eligible_from_itr(app)
    elif basis == "GSTR":
        base_amt, _ = eligible_from_gstr(app)
    elif basis == "ABB":
        base_amt, _ = eligible_from_abb(app)
    else:
        return 0

    ltv, _ = calculate_ltv_limit(app)
    income_limit, _ = eligible_by_income(app)

    if ltv <= 0:
        return 0

    return min(
        base_amt,
        ltv,
        income_limit,
        app["loan_cap_amount"],
        app["requested_loan_amount"]
    )
    
    
    


ALLOWED_PRODUCTS = {
    "LAE - Non-Loan",
    "LAE - Loan",
    "LAS - Existing",
    "LAS - New"
}


def run_bre(application):
    app = application["application_data"]

    results = {
        "decision": None,
        "eligibility_basis": None,
        "final_eligibility_amount": 0,
        "rejection_reason": None,
        "matched_rules": [],
        "rule_execution_order": [],
        "calculation_steps": []
    }

    if app["product_type"] not in ALLOWED_PRODUCTS:
        results["decision"] = "REJECTED"
        results["rejection_reason"] = f"Invalid product type: {app['product_type']}"
        return results

    results["rule_execution_order"].append("Age Check (Priority 4)")
    if not (21 <= app["age"] <= 60):
        results["decision"] = "REJECTED"
        results["rejection_reason"] = f"Age ({app['age']}) not within range"
        return results
    results["matched_rules"].append("Age OK")

    results["rule_execution_order"].append("Business Vintage (Priority 5)")
    if app["business_vintage_months"] < 6:
        results["decision"] = "REJECTED"
        results["rejection_reason"] = "Business vintage < 6 months"
        return results
    results["matched_rules"].append("Vintage OK")

    results["rule_execution_order"].append("CIBIL (Priority 6)")
    if app["cibil_score"] < 600:
        results["decision"] = "REJECTED"
        results["rejection_reason"] = "CIBIL < 600"
        return results
    results["matched_rules"].append("CIBIL OK")

    results["rule_execution_order"].append("DPD (Priority 7)")
    if app["dpd_days"] > 30:
        results["decision"] = "REJECTED"
        results["rejection_reason"] = "DPD > 30"
        return results
    results["matched_rules"].append("DPD OK")

    results["rule_execution_order"].append("Writeoff (Priority 8)")
    if app["writeoff_settlement_status"]:
        results["decision"] = "REJECTED"
        results["rejection_reason"] = "Writeoff found"
        return results
    results["matched_rules"].append("No Writeoff")



      # Income Dead Check (Priority 11)
    results["rule_execution_order"].append("Income Dead Check (Priority 11)")
    if app["income_dead"]:
        results["decision"] = "REJECTED"
        results["rejection_reason"] = "Income marked dead"
        return results
    results["matched_rules"].append("Income Active")



    # Select financial eligibility basis
    basis, amount, calc_steps = select_eligibility_basis(app)
    if basis is None:
        results["decision"] = "REJECTED"
        results["rejection_reason"] = "No documents (ITR/GSTR/ABB missing)"
        return results

    results["eligibility_basis"] = basis
    results["calculation_steps"].extend(calc_steps)

    # LTV + income + caps
    ltv, lt_steps = calculate_ltv_limit(app)
    income_limit, inc_steps = eligible_by_income(app)




    results["alternate_eligibility_amounts"] = {}





    if "alternate_eligibility_amounts" in results:
        print("\nAlternate Eligibility Amounts:")
        for k, v in results["alternate_eligibility_amounts"].items():
            print(f" - {k}: ₹{v:,.0f}")











    results["document_eligibility_amounts"] = {}

    if app["itr_available"]:
        itr_amt, _ = eligible_from_itr(app)
        results["document_eligibility_amounts"]["ITR"] = itr_amt

    if app["gstr_available"]:
        gstr_amt, _ = eligible_from_gstr(app)
        results["document_eligibility_amounts"]["GSTR"] = gstr_amt

    if app["average_bank_balance"] > 0:
        abb_amt, _ = eligible_from_abb(app)
        results["document_eligibility_amounts"]["ABB"] = abb_amt

    if ltv <= 0:
            results["decision"] = "REJECTED"
            results["rejection_reason"] = "LTV could not be calculated"
            return results






    loan_cap = app["loan_cap_amount"]
    requested = app["requested_loan_amount"]

    results["calculation_steps"].extend(lt_steps)
    results["calculation_steps"].extend(inc_steps)

    results["calculation_steps"].append(f"loan_cap = ₹{loan_cap:,}")
    results["calculation_steps"].append(f"requested_loan_amount = ₹{requested:,}")

    final_amt = min(amount, ltv, income_limit, loan_cap, requested)
    results["final_eligibility_amount"] = final_amt

    results["calculation_steps"].append(
        f"final_eligibility_amount = MIN({amount:,.0f}, {ltv:,.0f}, {income_limit:,.0f}, {loan_cap:,.0f}, {requested:,.0f}) = ₹{final_amt:,.0f}"
    )




    results["decision"] = "APPROVED"
    return results


    if "document_eligibility_amounts" in results:
        print("\nDocument Eligibility Amounts:")
        for k, v in results["document_eligibility_amounts"].items():
            print(f" - {k}: ₹{v:,.0f}")








def print_doc_output(input_json, results):
    print("=" * 45)

    print(f"Expected Result: {results['decision']}")

    if results["decision"] == "APPROVED":
        print(f"Expected Eligibility Basis: {results['eligibility_basis']}")
        print("Expected Calculation:")
        for step in results["calculation_steps"]:
            print(f"  - {step}")

    if "document_eligibility_amounts" in results:
        print("\nDocument Eligibility Amounts:")
        for k, v in results["document_eligibility_amounts"].items():
            print(f" - {k}: ₹{v:,.0f}")

        reason = f"{results['eligibility_basis']} based approval"

    else:
        print("Expected Eligibility Basis: None")
        print("Expected Calculation:")
        print("  (No calculation performed)")
        reason = results["rejection_reason"]

    print(f"\nReason: {reason}")
    print("=" * 45)



