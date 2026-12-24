from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum

class BusinessCategory(str, Enum):
    DAIRY = "Dairy & Livestock"
    RETAIL = "Retail & Grocery"
    TEXTILES = "Textiles & Apparel"
    AGRO_PROCESSING = "Agro-Processing & Food Products"
    HANDICRAFTS = "Handicrafts & Artisanal Goods"
    SERVICES = "Local Repair & Services"
    SOLAR_RENEWABLE = "Solar & Urja Micro-Enterprise"

class AdvisorInput(BaseModel):
    gram_panchayat: str = Field(..., description="Village / Gram Panchayat Name")
    block: str = Field(..., description="Block / Subdivision Name")
    district: str = Field(..., description="District Name")
    margin_capital: float = Field(..., gt=0, description="Available Margin Capital in INR (10% contribution)")
    business_category: BusinessCategory = Field(..., description="Target business sector")

class EMIQuarterSchedule(BaseModel):
    quarter: int
    is_moratorium: bool
    opening_balance: float
    principal_paid: float
    interest_paid: float
    total_payment: float
    closing_balance: float

class FinancialPlanResponse(BaseModel):
    scheme_name: str
    available_margin: float
    total_project_cost: float
    max_loan_eligibility: float
    sanctioned_loan_amount: float
    annual_interest_rate_pct: float
    tenure_years: int
    total_quarters: int
    moratorium_months: int
    moratorium_quarters: int
    quarterly_emi_post_moratorium: float
    working_capital_allocation: float
    fixed_asset_allocation: float
    schedule: List[EMIQuarterSchedule]

class SWOTMatrix(BaseModel):
    strengths: List[str]
    weaknesses: List[str]
    opportunities: List[str]
    threats: List[str]

class MarketReachAnalysis(BaseModel):
    radius_km: str
    estimated_consumer_base: int
    target_demographics: str
    primary_distribution_channels: List[str]

class CompetitorMapping(BaseModel):
    estimated_competitor_density: str
    competitor_count_in_block: int
    market_saturation_level: str
    differentiation_strategy: str

class PricingValuation(BaseModel):
    pricing_strategy: str
    regional_purchasing_power_index: str
    recommended_price_margin_pct: float
    estimated_monthly_revenue: float

class FeasibilityReportResponse(BaseModel):
    gram_panchayat: str
    block: str
    district: str
    business_category: str
    market_reach: MarketReachAnalysis
    opportunity_analysis: List[str]
    swot: SWOTMatrix
    threats_identification: List[str]
    competitor_mapping: CompetitorMapping
    pricing_valuation: PricingValuation

class ComprehensiveAdvisoryResponse(BaseModel):
    inputs: AdvisorInput
    financial_plan: FinancialPlanResponse
    feasibility_report: FeasibilityReportResponse