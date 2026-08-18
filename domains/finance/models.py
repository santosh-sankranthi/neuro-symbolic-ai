"""
domains/finance/models.py
Data models and schemas for Mortgage & Loan Underwriting.
"""

from typing import Literal
from pydantic import Field
from core.models import BaseDomainInput, BaseDomainOutput


class LoanApplicationPayload(BaseDomainInput):
    """
    Structured borrower loan application extracted from financial disclosures, tax forms, or conversational chat.
    """
    annual_income: float = Field(
        ...,
        ge=0.0,
        description="Gross annual household income in USD."
    )
    monthly_debt: float = Field(
        ...,
        ge=0.0,
        description="Total monthly recurring debt payments (credit cards, auto loans, student loans) in USD."
    )
    credit_score: int = Field(
        ...,
        ge=300,
        le=850,
        description="FICO / credit bureau score (300 - 850)."
    )
    requested_loan_amount: float = Field(
        ...,
        ge=0.0,
        description="Principal loan amount requested in USD."
    )
    property_value: float = Field(
        ...,
        ge=0.0,
        description="Appraised property / asset valuation in USD."
    )
    employment_years: float = Field(
        ...,
        ge=0.0,
        description="Continuous years in current profession or with current employer."
    )
    is_first_time_buyer: bool = Field(
        ...,
        description="Whether the applicant is a first-time home buyer."
    )


class LoanDecisionResult(BaseDomainOutput):
    """
    Deterministic underwriting outcome and risk-based loan terms.
    """
    decision: Literal["AUTO_APPROVED", "MANUAL_UNDERWRITING", "REJECTED"] = Field(
        ...,
        description="Underwriting decision."
    )
    approved_interest_rate: float = Field(
        ...,
        ge=0.0,
        description="Approved annual percentage rate (APR) in percent (e.g. 5.85)."
    )
    max_credit_limit: float = Field(
        ...,
        ge=0.0,
        description="Maximum approved borrowing limit in USD."
    )
    audit_reason: str = Field(
        ...,
        description="Regulatory and risk-tier underwriting explanation."
    )
