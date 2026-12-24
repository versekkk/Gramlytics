"""
Hyper-Local Business Feasibility Engine.
Generates localized market assessments tailored to village, block, and district demographics.
"""
from backend.models import (
    AdvisorInput,
    FeasibilityReportResponse,
    MarketReachAnalysis,
    SWOTMatrix,
    CompetitorMapping,
    PricingValuation,
    BusinessCategory
)

def generate_feasibility_report(inputs: AdvisorInput) -> FeasibilityReportResponse:
    gp = inputs.gram_panchayat
    block = inputs.block
    district = inputs.district
    cat = inputs.business_category
    margin = inputs.margin_capital
    project_cost = margin / 0.10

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
    
    info = sector_knowledge.get(cat, default_info)
    
    market_reach = MarketReachAnalysis(
        radius_km=info["reach_radius"],
        estimated_consumer_base=info["consumer_base"],
        target_demographics=f"Rural households, SHGs, and agrarian workers in {gp} & surrounding hamlets",
        primary_distribution_channels=info["channels"]
    )
    
    swot = SWOTMatrix(
        strengths=info["strengths"] + [f"Backing of ₹{margin:,.0f} Margin to unlock ₹{project_cost*0.9:,.0f} Loan"],
        weaknesses=info["weaknesses"],
        opportunities=info["opportunities"],
        threats=info["threats"]
    )
    
    comp_map = CompetitorMapping(
        estimated_competitor_density=info["comp_density"],
        competitor_count_in_block=info["comp_count"],
        market_saturation_level=info["saturation"],
        differentiation_strategy=f"Offer localized credit-friendly terms and direct delivery in {gp}"
    )
    
    pricing = PricingValuation(
        pricing_strategy=info["pricing_strat"],
        regional_purchasing_power_index=f"Rural Agrarian Index ({district} District)",
        recommended_price_margin_pct=info["margin_pct"],
        estimated_monthly_revenue=round(project_cost * info["rev_multiplier"], 2)
    )
    
    return FeasibilityReportResponse(
        gram_panchayat=gp,
        block=block,
        district=district,
        business_category=cat.value,
        market_reach=market_reach,
        opportunity_analysis=info["opportunities"],
        swot=swot,
        threats_identification=info["threats"],
        competitor_mapping=comp_map,
        pricing_valuation=pricing
    )