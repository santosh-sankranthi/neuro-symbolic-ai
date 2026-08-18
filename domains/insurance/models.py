"""
domains/insurance/models.py
Data models and schemas for Insurance Claims Settlement & Deductible Math.
"""

from typing import Literal
from pydantic import Field
from core.models import BaseDomainInput, BaseDomainOutput


class InsuranceClaimPayload(BaseDomainInput):
    """
    Structured insurance claim payload extracted from claims adjuster notes or customer report.
    """
    incident_type: Literal["COLLISION", "COMPREHENSIVE", "LIABILITY", "THEFT"] = Field(
        ...,
        description="Type of insurance incident."
    )
    claimed_loss: float = Field(
        ...,
        ge=0.0,
        description="Gross estimated cost of damage or loss in USD."
    )
    policy_deductible: float = Field(
        ...,
        ge=0.0,
        description="Policyholder's agreed deductible in USD."
    )
    driver_fault_ratio: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Proportion of fault attributed to the policyholder (0.0 = not at fault, 1.0 = 100% at fault)."
    )
    has_police_report: bool = Field(
        ...,
        description="Whether an official police or accident report is on file."
    )
    prior_claims_count: int = Field(
        ...,
        ge=0,
        description="Number of insurance claims filed in the last 3 years."
    )


class InsuranceDecisionResult(BaseDomainOutput):
    """
    Deterministic settlement outcome and calculated payout amount.
    """
    decision: Literal["AUTO_APPROVED_PAYOUT", "ADJUSTER_REVIEW", "FRAUD_INVESTIGATION", "DENIED"] = Field(
        ...,
        description="Final claim settlement status."
    )
    settlement_payout: float = Field(
        ...,
        ge=0.0,
        description="Calculated net indemnity payout in USD after fault allocation and deductible deduction."
    )
    audit_reason: str = Field(
        ...,
        description="Policy and mathematical rationale for the settlement decision."
    )
