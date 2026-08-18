"""
domains/expense/models.py
Data models and schemas for Corporate Travel & Expense Claim Approvals.
"""

from typing import Literal
from pydantic import Field
from core.models import BaseDomainInput, BaseDomainOutput


class ExpenseClaimPayload(BaseDomainInput):
    """
    Structured payload extracted by the Neural perception layer (LLM)
    representing the structured claim data to be injected into the Symbolic (Zen Engine DMN) layer.
    """
    expense_type: Literal["MEAL", "FLIGHT", "HOTEL", "OTHER"] = Field(
        ...,
        description="The category of the expense claim: MEAL, FLIGHT, HOTEL, or OTHER (e.g., taxi, transit, supplies)."
    )
    amount: float = Field(
        ...,
        ge=0.0,
        description="The monetary amount claimed in USD (must be non-negative)."
    )
    has_itemized_receipt: bool = Field(
        ...,
        description="Whether an itemized receipt or proof of payment was provided/attached (True) or missing/lost (False)."
    )
    is_preapproved: bool = Field(
        ...,
        description="Whether this expense was pre-approved by a manager or department prior to incurring (True/False)."
    )


class ExpenseDecisionResult(BaseDomainOutput):
    """
    Symbolic evaluation result computed deterministically by Zen Engine.
    """
    decision: Literal["AUTO_APPROVED", "MANAGER_REVIEW", "REJECTED"] = Field(
        ...,
        description="Final deterministic policy outcome."
    )
    reimbursement_ratio: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Fraction of the claim approved for reimbursement (0.0 to 1.0)."
    )
    audit_reason: str = Field(
        ...,
        description="Human-readable policy rationale explaining the deterministic rule match."
    )
