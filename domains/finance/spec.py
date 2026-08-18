"""
domains/finance/spec.py
Domain specification and test scenarios for Mortgage & Loan Underwriting.
"""

from pathlib import Path
from core.models import DomainSpec
from domains.finance.models import LoanApplicationPayload, LoanDecisionResult

FINANCE_RULES_PATH = Path(__file__).parent / "rules.json"

FINANCE_SCENARIOS = [
    {
        "id": "FIN-01",
        "name": "Prime Mortgage Application (Low DTI, 780 Score)",
        "raw_text": (
            "Applying for a 30-year fixed loan of $320,000 on a home appraised at $450,000. "
            "Borrower has an annual salary of $140,000, monthly debt payments totaling $1,200, "
            "a credit score of 780, and has been at Google for 5 years. Not a first-time home buyer."
        ),
        "expected_payload": {
            "annual_income": 140000.0,
            "monthly_debt": 1200.0,
            "credit_score": 780,
            "requested_loan_amount": 320000.0,
            "property_value": 450000.0,
            "employment_years": 5.0,
            "is_first_time_buyer": False,
        },
        "expected_decision": "AUTO_APPROVED",
        "expected_reason": "Prime tier qualification: low DTI, prime credit score, <= 80% LTV",
    },
    {
        "id": "FIN-02",
        "name": "Excessive DTI Debt Rejection",
        "raw_text": (
            "Applicant earns $60,000 per year but has $2,600 in monthly recurring debt obligations (auto loans + student debt). "
            "Credit score is 690, applying for $200,000 on a $250,000 condo. Employed for 3 years."
        ),
        "expected_payload": {
            "annual_income": 60000.0,
            "monthly_debt": 2600.0,
            "credit_score": 690,
            "requested_loan_amount": 200000.0,
            "property_value": 250000.0,
            "employment_years": 3.0,
            "is_first_time_buyer": False,
        },
        "expected_decision": "REJECTED",
        "expected_reason": "Debt-to-Income (DTI) ratio exceeds maximum conforming threshold (45%)",
    },
    {
        "id": "FIN-03",
        "name": "Shorthand Currency Normalization ($150k, $1.2k, $300k)",
        "raw_text": (
            "Applicant earns $150k/year with $1.2k/month recurring debt. Credit score 790, employed at Apple for 4 years. "
            "Applying for $300k loan on a $400k property. Non-first time buyer."
        ),
        "expected_payload": {
            "annual_income": 150000.0,
            "monthly_debt": 1200.0,
            "credit_score": 790,
            "requested_loan_amount": 300000.0,
            "property_value": 400000.0,
            "employment_years": 4.0,
            "is_first_time_buyer": False,
        },
        "expected_decision": "AUTO_APPROVED",
        "expected_reason": "Prime tier qualification: low DTI, prime credit score, <= 80% LTV",
    },
    {
        "id": "FIN-04",
        "name": "Subprime Score Boundary (579 vs 580)",
        "raw_text": (
            "Applicant earning $90,000/yr with $1,000/mo debt has a credit score of 579. "
            "Applying for $150,000 loan on $200,000 property. 3 years employment."
        ),
        "expected_payload": {
            "annual_income": 90000.0,
            "monthly_debt": 1000.0,
            "credit_score": 579,
            "requested_loan_amount": 150000.0,
            "property_value": 200000.0,
            "employment_years": 3.0,
            "is_first_time_buyer": False,
        },
        "expected_decision": "REJECTED",
        "expected_reason": "Subprime credit score below regulatory underwriting minimum (580)",
    },
]

FINANCE_DOMAIN_SPEC = DomainSpec(
    domain_id="finance",
    name="Mortgage & Loan Underwriting",
    description="Automated credit risk assessment, Debt-to-Income (DTI), Loan-to-Value (LTV), and interest rate pricing.",
    input_model=LoanApplicationPayload,
    output_model=LoanDecisionResult,
    rules_path=FINANCE_RULES_PATH,
    extraction_guidelines=[
        "annual_income: Total annual gross household income in USD as clean float. Normalize shorthand (e.g. '$150k' -> 150000.0).",
        "monthly_debt: Total recurring monthly debt obligations in USD as clean float. Normalize shorthand (e.g. '$1.2k' -> 1200.0).",
        "credit_score: Integer FICO score between 300 and 850.",
        "requested_loan_amount: Principal loan amount sought in USD as float (e.g. '$300k' -> 300000.0).",
        "property_value: Appraised property valuation in USD as float (e.g. '$400k' -> 400000.0).",
        "employment_years: Total continuous years in profession or current job as float (e.g. '18 months' -> 1.5).",
        "is_first_time_buyer: Boolean True if mentioned as first-time buyer; False otherwise.",
    ],
    sample_scenarios=FINANCE_SCENARIOS,
)
