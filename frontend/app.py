import sys 
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))


"""
Production FastAPI Application.
Exposes endpoints for scheme computation, feasibility reporting, and complete advisory dossiers.
"""
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from backend.models import (
    AdvisorInput,
    FinancialPlanResponse,
    FeasibilityReportResponse,
    ComprehensiveAdvisoryResponse
)
from backend.financial_engine import calculate_financial_roadmap
from backend.feasibility_engine import generate_feasibility_report
from backend.config import MICRO_FINANCE_SCHEME, TERM_LOAN_SCHEME

app = FastAPI(
    title="AI Rural Business Advisory REST API",
    description="Backend microservice for SCA Concessional Scheme Structuring (10% Margin / 90% Loan) & Rural Business Feasibility.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/v1/schemes", tags=["Schemes"])
def list_schemes():
    return {
        "beneficiary_margin_required_pct": 10.0,
        "sca_concessional_loan_pct": 90.0,
        "schemes": [MICRO_FINANCE_SCHEME, TERM_LOAN_SCHEME]
    }

@app.post("/api/v1/financial-plan", response_model=FinancialPlanResponse, tags=["Financial Engine"])
def compute_financial_plan(inputs: AdvisorInput):
    return calculate_financial_roadmap(inputs.margin_capital)

@app.post("/api/v1/feasibility", response_model=FeasibilityReportResponse, tags=["Feasibility Engine"])
def compute_feasibility(inputs: AdvisorInput):
    return generate_feasibility_report(inputs)

@app.post("/api/v1/advisory-suite", response_model=ComprehensiveAdvisoryResponse, tags=["Complete Suite"])
def generate_full_advisory_dossier(inputs: AdvisorInput):
    fin_plan = calculate_financial_roadmap(inputs.margin_capital)
    feas_report = generate_feasibility_report(inputs)
    return ComprehensiveAdvisoryResponse(
        inputs=inputs,
        financial_plan=fin_plan,
        feasibility_report=feas_report
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)

"""
Streamlit Web UI Dashboard.
Interactive financial scheme calculator, quarterly EMI schedule viewer, feasibility explorer, and dossier export.
"""
import streamlit as st
import pandas as pd
import json
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.models import AdvisorInput, BusinessCategory
from backend.financial_engine import calculate_financial_roadmap
from backend.feasibility_engine import generate_feasibility_report

st.set_page_config(page_title="Rural Enterprise AI Assistant", page_icon="🌾", layout="wide")

st.title("🌾 AI Rural Business Advisory & Financial Structuring Assistant")
st.caption("Empowering Rural Micro-Entrepreneurs with Hyper-Local Market Feasibility & SCA Scheme Calculations (10% Margin / 90% Loan)")

st.sidebar.header("📍 Entrepreneur Inputs")
gp = st.sidebar.text_input("Gram Panchayat (Village)", value="Rampur")
block = st.sidebar.text_input("Block / Subdivision", value="Anandpur")
district = st.sidebar.text_input("District", value="Sehore")

category_options = [c.value for c in BusinessCategory]
selected_cat_str = st.sidebar.selectbox("Proposed Business Sector", options=category_options)
selected_cat = next(c for c in BusinessCategory if c.value == selected_cat_str)

margin_capital = st.sidebar.number_input(
    "Available Margin Capital (₹)", 
    min_value=1000.0, 
    max_value=10000000.0, 
    value=100000.0, 
    step=5000.0,
    help="10% contribution required by beneficiary under SCA scheme"
)

inputs = AdvisorInput(
    gram_panchayat=gp,
    block=block,
    district=district,
    margin_capital=margin_capital,
    business_category=selected_cat
)

fin_plan = calculate_financial_roadmap(inputs.margin_capital)
feas_report = generate_feasibility_report(inputs)

st.markdown("### 📊 Financial Eligibility Overview")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Available Margin (10%)", f"₹{fin_plan.available_margin:,.2f}")
col2.metric("Total Project Cost", f"₹{fin_plan.total_project_cost:,.2f}")
col3.metric("Eligible SCA Loan (90%)", f"₹{fin_plan.sanctioned_loan_amount:,.2f}")
col4.metric("Selected Scheme", fin_plan.scheme_name)

tab1, tab2, tab3 = st.tabs(["💰 Financial Calculator & EMI", "🔍 Hyper-Local Feasibility", "📄 Download Project Dossier"])

with tab1:
    st.subheader(f"Scheme Selected: {fin_plan.scheme_name}")
    st.info(f"**Interest Rate:** {fin_plan.annual_interest_rate_pct}% p.a. | **Tenure:** {fin_plan.tenure_years} Years ({fin_plan.total_quarters} Quarters) | **Moratorium:** {fin_plan.moratorium_months} Months ({fin_plan.moratorium_quarters} Quarter/s)")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.write(f"• **Fixed Asset / Equipment Investment (70%):** ₹{fin_plan.fixed_asset_allocation:,.2f}")
        st.write(f"• **Working Capital Reserve (30%):** ₹{fin_plan.working_capital_allocation:,.2f}")
    with col_b:
        st.write(f"• **Post-Moratorium Quarterly EMI:** ₹{fin_plan.quarterly_emi_post_moratorium:,.2f}")
        
    st.markdown("#### Quarterly Amortization Schedule")
    schedule_data = [s.dict() for s in fin_plan.schedule]
    df_sched = pd.DataFrame(schedule_data)
    df_sched.columns = ["Quarter", "Moratorium?", "Opening Bal (₹)", "Principal (₹)", "Interest (₹)", "Total Payment (₹)", "Closing Bal (₹)"]
    st.dataframe(df_sched, use_container_width=True)

with tab2:
    st.subheader(f"Feasibility Study: {selected_cat_str} in {gp}, {block}")
    
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        st.markdown("#### 📍 Market Reach (5-10 km Radius)")
        st.write(f"• **Reach Radius:** {feas_report.market_reach.radius_km}")
        st.write(f"• **Consumer Base:** {feas_report.market_reach.estimated_consumer_base:,} local residents")
        st.write(f"• **Target Group:** {feas_report.market_reach.target_demographics}")
        st.write("**Distribution Channels:**")
        for ch in feas_report.market_reach.primary_distribution_channels:
            st.write(f"  - {ch}")
            
    with col_f2:
        st.markdown("#### 🎯 Competitor Density & Revenue Valuation")
        st.write(f"• **Competitor Density:** {feas_report.competitor_mapping.estimated_competitor_density}")
        st.write(f"• **Competitors in Block:** {feas_report.competitor_mapping.competitor_count_in_block}")
        st.write(f"• **Recommended Margin:** {feas_report.pricing_valuation.recommended_price_margin_pct}%")
        st.write(f"• **Est. Monthly Revenue:** ₹{feas_report.pricing_valuation.estimated_monthly_revenue:,.2f}")

    st.markdown("#### 🛡️ SWOT Analysis & Threat Assessment")
    col_sw1, col_sw2 = st.columns(2)
    with col_sw1:
        st.success("**Strengths**\n" + "\n".join([f"- {s}" for s in feas_report.swot.strengths]))
        st.warning("**Weaknesses**\n" + "\n".join([f"- {w}" for w in feas_report.swot.weaknesses]))
    with col_sw2:
        st.info("**Opportunities**\n" + "\n".join([f"- {o}" for o in feas_report.swot.opportunities]))
        st.error("**Threats**\n" + "\n".join([f"- {t}" for t in feas_report.swot.threats]))

with tab3:
    st.subheader("📥 Official Application Project Dossier")
    dossier = {
        "location": {"gram_panchayat": gp, "block": block, "district": district},
        "financial_plan": fin_plan.dict(),
        "feasibility_report": feas_report.dict()
    }
    st.download_button(
        label="Download Project Dossier (JSON)",
        data=json.dumps(dossier, indent=2),
        file_name=f"Project_Dossier_{gp}_{selected_cat_str}.json",
        mime="application/json"
    )