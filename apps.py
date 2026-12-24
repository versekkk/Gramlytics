"""
Udyam Sathi AI (Gramlytics) - Single-File Full-Stack Streamlit Application
AI Rural Business Advisory & Financial Structuring Assistant
Run with: streamlit run app.py
"""
import streamlit as st
import pandas as pd
import json
from enum import Enum

# ==========================================
# 1. CONFIGURATION & SCHEME DEFINITIONS
# ==========================================
BENEFICIARY_MARGIN_RATIO = 0.10  # 10% Margin Contribution
SCA_LOAN_RATIO = 0.90            # 90% Concessional Loan

MICRO_FINANCE_SCHEME = {
    "name": "Micro Finance Scheme",
    "interest_rate_pa": 0.065,         # 6.5% p.a.
    "tenure_years": 3,                 # 3 years = 12 quarters
    "moratorium_months": 3,            # 3 months = 1 quarter
    "max_project_cost": 140000.0,      # Max ₹1.40 Lakh
    "max_loan_cap": 125000.0           # Max ₹1.25 Lakh
}

TERM_LOAN_SCHEME = {
    "name": "Term Loan Scheme",
    "interest_rate_pa": 0.080,         # 8.0% p.a.
    "tenure_years": 7,                 # 7 years = 28 quarters
    "moratorium_months": 6,            # 6 months = 2 quarters
    "max_project_cost": 5000000.0,     # Max ₹50.00 Lakh
    "max_loan_cap": 4500000.0          # Max ₹45.00 Lakh
}

class BusinessCategory(str, Enum):
    DAIRY = "Dairy & Livestock"
    RETAIL = "Retail & Grocery"
    TEXTILES = "Textiles & Apparel"
    AGRO_PROCESSING = "Agro-Processing & Food Products"
    HANDICRAFTS = "Handicrafts & Artisanal Goods"
    SERVICES = "Local Repair & Services"
    SOLAR_RENEWABLE = "Solar & Urja Micro-Enterprise"

# ==========================================
# 2. FINANCIAL CALCULATOR & SCHEME ROUTER
# ==========================================
def calculate_financial_plan(margin_capital: float):
    project_cost = margin_capital / BENEFICIARY_MARGIN_RATIO
    raw_loan = project_cost * SCA_LOAN_RATIO
    
    if project_cost < MICRO_FINANCE_SCHEME["max_project_cost"]:
        scheme = MICRO_FINANCE_SCHEME
    else:
        scheme = TERM_LOAN_SCHEME
        
    sanctioned_loan = min(raw_loan, scheme["max_loan_cap"])
    
    interest_rate_pa = scheme["interest_rate_pa"]
    tenure_years = scheme["tenure_years"]
    moratorium_months = scheme["moratorium_months"]
    
    total_quarters = tenure_years * 4
    moratorium_quarters = moratorium_months // 3
    active_quarters = total_quarters - moratorium_quarters
    quarterly_rate = interest_rate_pa / 4.0
    
    if active_quarters > 0 and quarterly_rate > 0:
        numerator = quarterly_rate * ((1 + quarterly_rate) ** active_quarters)
        denominator = ((1 + quarterly_rate) ** active_quarters) - 1
        quarterly_emi = sanctioned_loan * (numerator / denominator)
    else:
        quarterly_emi = sanctioned_loan / active_quarters if active_quarters > 0 else 0.0
        
    schedule = []
    balance = sanctioned_loan
    
    # Moratorium period
    for q in range(1, moratorium_quarters + 1):
        interest_paid = round(balance * quarterly_rate, 2)
        schedule.append({
            "quarter": q,
            "is_moratorium": True,
            "opening_balance": round(balance, 2),
            "principal_paid": 0.0,
            "interest_paid": interest_paid,
            "total_payment": interest_paid,
            "closing_balance": round(balance, 2)
        })
        
    # Active repayment period
    for q in range(moratorium_quarters + 1, total_quarters + 1):
        interest_paid = round(balance * quarterly_rate, 2)
        if q == total_quarters:
            principal_paid = round(balance, 2)
            total_payment = round(principal_paid + interest_paid, 2)
            closing_balance = 0.0
        else:
            principal_paid = round(quarterly_emi - interest_paid, 2)
            total_payment = round(quarterly_emi, 2)
            closing_balance = round(balance - principal_paid, 2)
            
        schedule.append({
            "quarter": q,
            "is_moratorium": False,
            "opening_balance": round(balance, 2),
            "principal_paid": principal_paid,
            "interest_paid": interest_paid,
            "total_payment": total_payment,
            "closing_balance": max(0.0, closing_balance)
        })
        balance = closing_balance
        
    return {
        "scheme_name": scheme["name"],
        "available_margin": round(margin_capital, 2),
        "total_project_cost": round(project_cost, 2),
        "max_loan_eligibility": round(raw_loan, 2),
        "sanctioned_loan_amount": round(sanctioned_loan, 2),
        "annual_interest_rate_pct": interest_rate_pa * 100,
        "tenure_years": tenure_years,
        "total_quarters": total_quarters,
        "moratorium_months": moratorium_months,
        "moratorium_quarters": moratorium_quarters,
        "quarterly_emi_post_moratorium": round(quarterly_emi, 2),
        "working_capital_allocation": round(project_cost * 0.30, 2),
        "fixed_asset_allocation": round(project_cost * 0.70, 2),
        "schedule": schedule
    }

# ==========================================
# 3. HYPER-LOCAL FEASIBILITY ENGINE
# ==========================================
def generate_feasibility_report(gp: str, block: str, district: str, category: BusinessCategory, margin: float):
    project_cost = margin / BENEFICIARY_MARGIN_RATIO
    
    sector_knowledge = {
        BusinessCategory.DAIRY: {
            "reach_radius": "5 to 8 km",
            "consumer_base": 12000,
            "channels": ["Village Dairy Cooperative Center", "Block Milk Federation Chilling Plant", "Local Retail Shops"],
            "opportunities": [
                f"High unserved demand for chilled milk & value-added curd in {gp}",
                f"Direct bulk supply contract potential with chilling plant in {block}",
                "Integration with fodder production to reduce feeding overheads"
            ],
            "strengths": ["Consistent daily cash flow", "Concessional 90% loan backing", "High rural liquid market"],
            "weaknesses": ["Perishability of raw milk without instant chilling", "High initial cattle purchase cost"],
            "threats": [
                "Seasonal fodder price volatility in summer months",
                "Livestock health risks during monsoon",
                "Single-buyer dependence on local private collectors"
            ],
            "comp_density": "Moderate (4-6 micro units per Gram Panchayat)",
            "comp_count": 5,
            "saturation": "Medium - High growth scope via organized cold chain",
            "pricing_strat": "Cost-plus pricing anchored against Cooperative Milk Federation baseline",
            "margin_pct": 18.5,
            "rev_multiplier": 0.22
        },
        BusinessCategory.RETAIL: {
            "reach_radius": "5 to 10 km",
            "consumer_base": 18000,
            "channels": ["Direct Storefront Counter", "Doorstep Delivery to Remote Hamlets", "Weekly Village Haat (Market)"],
            "opportunities": [
                f"Absence of organized general store stocking packaged FMCG in lower {gp}",
                "Demand for UPI/Digital payment enabled rural retail counter",
                "Bundled sales of agrarian tools during sowing seasons"
            ],
            "strengths": ["Low technical entry barrier", "Diverse product portfolio mitigates inventory risk"],
            "weaknesses": ["Working capital locked in village customer credit", "Narrow profit margins per item"],
            "threats": [
                "Wholesale transport delays from District headquarter during monsoons",
                "Price undercutting by urban wholesale markets"
            ],
            "comp_density": "High (8-12 informal stores per block hub)",
            "comp_count": 10,
            "saturation": "High - Requires hyper-local stock differentiation",
            "pricing_strat": "Competitive value pricing with seasonal discount bundling",
            "margin_pct": 12.0,
            "rev_multiplier": 0.30
        }
    }
    
    default_info = {
        "reach_radius": "5 to 10 km",
        "consumer_base": 14000,
        "channels": ["Direct Village Counter", "Block Micro-Distributors", "Weekly Market (Haat)"],
        "opportunities": [
            f"Underserved market niche for micro-enterprise in {gp}",
            f"Demand cluster identification across {block} block",
            "Synergy with Gram Panchayat rural development schemes"
        ],
        "strengths": ["Supported by 10% Margin & 90% SCA Concessional Credit", "Strong hyper-local network"],
        "weaknesses": ["Lack of formal digital bookkeeping", "Initial working capital limits"],
        "threats": ["Supply chain transportation bottlenecks", "Seasonal demand fluctuations"],
        "comp_density": "Moderate (3-5 informal players in block)",
        "comp_count": 4,
        "saturation": "Moderate",
        "pricing_strat": "Penetration pricing aligned with regional purchasing power",
        "margin_pct": 16.0,
        "rev_multiplier": 0.20
    }
    
    info = sector_knowledge.get(category, default_info)
    
    return {
        "gram_panchayat": gp,
        "block": block,
        "district": district,
        "business_category": category.value,
        "market_reach": {
            "radius_km": info["reach_radius"],
            "estimated_consumer_base": info["consumer_base"],
            "target_demographics": f"Rural households, SHGs, and agrarian workers in {gp} & surrounding hamlets",
            "primary_distribution_channels": info["channels"]
        },
        "opportunities": info["opportunities"],
        "swot": {
            "strengths": info["strengths"] + [f"Backing of ₹{margin:,.0f} Margin to unlock ₹{project_cost*0.9:,.0f} Loan"],
            "weaknesses": info["weaknesses"],
            "opportunities": info["opportunities"],
            "threats": info["threats"]
        },
        "competitor_mapping": {
            "estimated_competitor_density": info["comp_density"],
            "competitor_count_in_block": info["comp_count"],
            "market_saturation_level": info["saturation"],
            "differentiation_strategy": f"Offer localized credit-friendly terms and direct delivery in {gp}"
        },
        "pricing_valuation": {
            "pricing_strategy": info["pricing_strat"],
            "regional_purchasing_power_index": f"Rural Agrarian Index ({district} District)",
            "recommended_price_margin_pct": info["margin_pct"],
            "estimated_monthly_revenue": round(project_cost * info["rev_multiplier"], 2)
        }
    }

# ==========================================
# 4. STREAMLIT USER INTERFACE DASHBOARD
# ==========================================
st.set_page_config(page_title="Udyam Sathi AI", page_icon="🌾", layout="wide")

st.title("🌾 Udyam Sathi AI (Gramlytics)")
st.caption("AI-Driven Hyper-Local Business Advisory & SCA Concessional Financial Assistant (10% Margin / 90% Loan)")

st.sidebar.header("📍 Entrepreneur Inputs")
gp = st.sidebar.text_input("Gram Panchayat (Village)", value="Rampur")
block = st.sidebar.text_input("Block / Subdivision", value="Anandpur")
district = st.sidebar.text_input("District", value="Sehore")

cat_options = [c.value for c in BusinessCategory]
selected_cat_str = st.sidebar.selectbox("Proposed Business Sector", options=cat_options)
selected_cat = next(c for c in BusinessCategory if c.value == selected_cat_str)

margin_capital = st.sidebar.number_input(
    "Available Margin Capital (₹)", 
    min_value=1000.0, 
    max_value=10000000.0, 
    value=100000.0, 
    step=5000.0,
    help="10% contribution required by beneficiary under SCA scheme"
)

fin_plan = calculate_financial_plan(margin_capital)
feas_report = generate_feasibility_report(gp, block, district, selected_cat, margin_capital)

st.markdown("### 📊 Financial Eligibility Overview")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Available Margin (10%)", f"₹{fin_plan['available_margin']:,.2f}")
col2.metric("Total Project Cost", f"₹{fin_plan['total_project_cost']:,.2f}")
col3.metric("Eligible SCA Loan (90%)", f"₹{fin_plan['sanctioned_loan_amount']:,.2f}")
col4.metric("Selected Scheme", fin_plan['scheme_name'])

tab1, tab2, tab3 = st.tabs(["💰 Financial Calculator & EMI", "🔍 Hyper-Local Feasibility", "📄 Download Project Dossier"])

with tab1:
    st.subheader(f"Scheme Selected: {fin_plan['scheme_name']}")
    st.info(f"**Interest Rate:** {fin_plan['annual_interest_rate_pct']}% p.a. | **Tenure:** {fin_plan['tenure_years']} Years ({fin_plan['total_quarters']} Quarters) | **Moratorium:** {fin_plan['moratorium_months']} Months ({fin_plan['moratorium_quarters']} Quarter/s)")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.write(f"• **Fixed Asset / Equipment Investment (70%):** ₹{fin_plan['fixed_asset_allocation']:,.2f}")
        st.write(f"• **Working Capital Reserve (30%):** ₹{fin_plan['working_capital_allocation']:,.2f}")
    with col_b:
        st.write(f"• **Post-Moratorium Quarterly EMI:** ₹{fin_plan['quarterly_emi_post_moratorium']:,.2f}")
        
    st.markdown("#### Quarterly Amortization Schedule")
    df_sched = pd.DataFrame(fin_plan['schedule'])
    df_sched.columns = ["Quarter", "Moratorium?", "Opening Bal (₹)", "Principal (₹)", "Interest (₹)", "Total Payment (₹)", "Closing Bal (₹)"]
    st.dataframe(df_sched, use_container_width=True)

with tab2:
    st.subheader(f"Feasibility Study: {selected_cat_str} in {gp}, {block}")
    
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        st.markdown("#### 📍 Market Reach (5-10 km Radius)")
        st.write(f"• **Reach Radius:** {feas_report['market_reach']['radius_km']}")
        st.write(f"• **Consumer Base:** {feas_report['market_reach']['estimated_consumer_base']:,} local residents")
        st.write(f"• **Target Group:** {feas_report['market_reach']['target_demographics']}")
        st.write("**Distribution Channels:**")
        for ch in feas_report['market_reach']['primary_distribution_channels']:
            st.write(f"  - {ch}")
            
    with col_f2:
        st.markdown("#### 🎯 Competitor Density & Revenue Valuation")
        st.write(f"• **Competitor Density:** {feas_report['competitor_mapping']['estimated_competitor_density']}")
        st.write(f"• **Competitors in Block:** {feas_report['competitor_mapping']['competitor_count_in_block']}")
        st.write(f"• **Recommended Margin:** {feas_report['pricing_valuation']['recommended_price_margin_pct']}%")
        st.write(f"• **Est. Monthly Revenue:** ₹{feas_report['pricing_valuation']['estimated_monthly_revenue']:,.2f}")

    st.markdown("#### 🛡️ SWOT Analysis & Threat Assessment")
    col_sw1, col_sw2 = st.columns(2)
    with col_sw1:
        st.success("**Strengths**\n" + "\n".join([f"- {s}" for s in feas_report['swot']['strengths']]))
        st.warning("**Weaknesses**\n" + "\n".join([f"- {w}" for w in feas_report['swot']['weaknesses']]))
    with col_sw2:
        st.info("**Opportunities**\n" + "\n".join([f"- {o}" for o in feas_report['swot']['opportunities']]))
        st.error("**Threats**\n" + "\n".join([f"- {t}" for t in feas_report['swot']['threats']]))

with tab3:
    st.subheader("📥 Official Application Project Dossier")
    dossier = {
        "location": {"gram_panchayat": gp, "block": block, "district": district},
        "financial_plan": fin_plan,
        "feasibility_report": feas_report
    }
    st.download_button(
        label="Download Project Dossier (JSON)",
        data=json.dumps(dossier, indent=2),
        file_name=f"Project_Dossier_{gp}_{selected_cat_str}.json",
        mime="application/json"
    )
