"""
Configuration parameters for State Channelizing Agency (SCA/CA) Concessional Schemes.
"""

BENEFICIARY_MARGIN_RATIO = 0.10  # 10% Margin Contribution
SCA_LOAN_RATIO = 0.90            # 90% Concessional Loan Funding

MICRO_FINANCE_MAX_PROJECT_COST = 140000.0   # Up to ₹1.40 Lakh
MICRO_FINANCE_MAX_LOAN = 125000.0           # Capped at ₹1.25 Lakh
TERM_LOAN_MAX_PROJECT_COST = 5000000.0      # Up to ₹50.00 Lakh
TERM_LOAN_MAX_LOAN = 4500000.0              # Capped at ₹45.00 Lakh

MICRO_FINANCE_SCHEME = {
    "name": "Micro Finance Scheme",
    "interest_rate_pa": 0.065,         # 6.5% p.a.
    "tenure_years": 3,                 # 3 years = 12 quarters
    "moratorium_months": 3,            # 3 months = 1 quarter
    "max_project_cost": MICRO_FINANCE_MAX_PROJECT_COST,
    "max_loan_cap": MICRO_FINANCE_MAX_LOAN
}

TERM_LOAN_SCHEME = {
    "name": "Term Loan Scheme",
    "interest_rate_pa": 0.080,         # 8.0% p.a.
    "tenure_years": 7,                 # 7 years = 28 quarters
    "moratorium_months": 6,            # 6 months = 2 quarters
    "max_project_cost": TERM_LOAN_MAX_PROJECT_COST,
    "max_loan_cap": TERM_LOAN_MAX_LOAN
}