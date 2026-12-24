"""
Smart Financial Calculator & Scheme Router Engine.
Calculates project cost, routes schemes, and generates quarterly moratorium-adjusted repayment schedules.
"""
from backend.config import (
    BENEFICIARY_MARGIN_RATIO,
    SCA_LOAN_RATIO,
    MICRO_FINANCE_SCHEME,
    TERM_LOAN_SCHEME
)
from backend.models import FinancialPlanResponse, EMIQuarterSchedule

def calculate_financial_roadmap(margin_capital: float) -> FinancialPlanResponse:
    # 1. Project Cost = Margin / 10%
    total_project_cost = margin_capital / BENEFICIARY_MARGIN_RATIO
    
    # 2. Maximum Loan = 90% of Project Cost
    raw_loan_eligibility = total_project_cost * SCA_LOAN_RATIO
    
    # 3. Scheme Auto-Selection Router
    if total_project_cost < MICRO_FINANCE_SCHEME["max_project_cost"]:
        scheme = MICRO_FINANCE_SCHEME
    else:
        scheme = TERM_LOAN_SCHEME
        
    sanctioned_loan = min(raw_loan_eligibility, scheme["max_loan_cap"])
    
    interest_rate_pa = scheme["interest_rate_pa"]
    tenure_years = scheme["tenure_years"]
    moratorium_months = scheme["moratorium_months"]
    
    total_quarters = tenure_years * 4
    moratorium_quarters = moratorium_months // 3
    active_quarters = total_quarters - moratorium_quarters
    quarterly_rate = interest_rate_pa / 4.0
    
    # Quarterly EMI Formula post-moratorium
    if active_quarters > 0 and quarterly_rate > 0:
        numerator = quarterly_rate * ((1 + quarterly_rate) ** active_quarters)
        denominator = ((1 + quarterly_rate) ** active_quarters) - 1
        quarterly_emi = sanctioned_loan * (numerator / denominator)
    else:
        quarterly_emi = sanctioned_loan / active_quarters if active_quarters > 0 else 0.0
        
    schedule = []
    balance = sanctioned_loan
    
    # Moratorium Quarters (Interest-Serviced Period)
    for q in range(1, moratorium_quarters + 1):
        interest_paid = round(balance * quarterly_rate, 2)
        schedule.append(EMIQuarterSchedule(
            quarter=q,
            is_moratorium=True,
            opening_balance=round(balance, 2),
            principal_paid=0.0,
            interest_paid=interest_paid,
            total_payment=interest_paid,
            closing_balance=round(balance, 2)
        ))
        
    # Active Amortization Quarters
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
            
        schedule.append(EMIQuarterSchedule(
            quarter=q,
            is_moratorium=False,
            opening_balance=round(balance, 2),
            principal_paid=principal_paid,
            interest_paid=interest_paid,
            total_payment=total_payment,
            closing_balance=max(0.0, closing_balance)
        ))
        balance = closing_balance
        
    working_capital = round(total_project_cost * 0.30, 2)
    fixed_assets = round(total_project_cost * 0.70, 2)
    
    return FinancialPlanResponse(
        scheme_name=scheme["name"],
        available_margin=round(margin_capital, 2),
        total_project_cost=round(total_project_cost, 2),
        max_loan_eligibility=round(raw_loan_eligibility, 2),
        sanctioned_loan_amount=round(sanctioned_loan, 2),
        annual_interest_rate_pct=interest_rate_pa * 100,
        tenure_years=tenure_years,
        total_quarters=total_quarters,
        moratorium_months=moratorium_months,
        moratorium_quarters=moratorium_quarters,
        quarterly_emi_post_moratorium=round(quarterly_emi, 2),
        working_capital_allocation=working_capital,
        fixed_asset_allocation=fixed_assets,
        schedule=schedule
    )