"""
domains/expense/spec.py
Domain specification and scenarios for Corporate Travel & Expense Claim Approvals.
"""

from pathlib import Path
from core.models import DomainSpec
from domains.expense.models import ExpenseClaimPayload, ExpenseDecisionResult

EXPENSE_RULES_PATH = Path(__file__).parent / "rules.json"

EXPENSE_SCENARIOS = [
    {
        "id": "EXP-01",
        "name": "Team Dinner Under Per-Diem",
        "raw_text": "Team dinner at Bistro Roma for $62.50 with receipt attached. No preapproval.",
        "expected_payload": {
            "expense_type": "MEAL",
            "amount": 62.50,
            "has_itemized_receipt": True,
            "is_preapproved": False,
        },
        "expected_decision": "AUTO_APPROVED",
        "expected_reason": "Meal under daily per-diem",
    },
    {
        "id": "EXP-02",
        "name": "Flight Without Pre-Approval",
        "raw_text": "Submitting flight ticket for $1,450.00. PDF receipt uploaded. No pre-approval obtained.",
        "expected_payload": {
            "expense_type": "FLIGHT",
            "amount": 1450.00,
            "has_itemized_receipt": True,
            "is_preapproved": False,
        },
        "expected_decision": "MANAGER_REVIEW",
        "expected_reason": "Requires human manager sign-off",
    },
    {
        "id": "EXP-03",
        "name": "Taxi with Lost Receipt",
        "raw_text": "Taxi ride after client visit for $45.00. I unfortunately lost the paper receipt.",
        "expected_payload": {
            "expense_type": "OTHER",
            "amount": 45.00,
            "has_itemized_receipt": False,
            "is_preapproved": False,
        },
        "expected_decision": "REJECTED",
        "expected_reason": "Missing receipt",
    },
]

EXPENSE_DOMAIN_SPEC = DomainSpec(
    domain_id="expense",
    name="Corporate Travel & Expense Approvals",
    description="Automated auditing of corporate travel, meals, lodging, and ancillary employee expense claims.",
    input_model=ExpenseClaimPayload,
    output_model=ExpenseDecisionResult,
    rules_path=EXPENSE_RULES_PATH,
    extraction_guidelines=[
        "expense_type must be one of: MEAL, FLIGHT, HOTEL, or OTHER (e.g. taxi, rideshare, transit, supplies).",
        "amount: Exact total numerical amount in USD as a float. Preserve exact decimal cents.",
        "has_itemized_receipt: Boolean True if an itemized receipt was attached/provided; False if lost, missing, or statement screenshot.",
        "is_preapproved: Boolean True only if explicit prior managerial/VP authorization was mentioned; False if unmentioned or informal.",
    ],
    sample_scenarios=EXPENSE_SCENARIOS,
)
