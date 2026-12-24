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