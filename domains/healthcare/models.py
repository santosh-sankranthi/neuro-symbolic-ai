"""
domains/healthcare/models.py
Data models and schemas for Clinical Prior-Authorization & Diagnostic Triage.
"""

from typing import Literal
from pydantic import Field
from core.models import BaseDomainInput, BaseDomainOutput


class PriorAuthPayload(BaseDomainInput):
    """
    Structured clinical prior authorization payload extracted from physician notes or patient records.
    """
    patient_age: int = Field(
        ...,
        ge=0,
        le=130,
        description="Age of the patient in years."
    )
    requested_procedure: Literal["MRI", "CT_SCAN", "SURGERY", "PHYSICAL_THERAPY", "XRAY"] = Field(
        ...,
        description="The requested medical procedure or imaging study."
    )
    conservative_therapy_weeks: int = Field(
        ...,
        ge=0,
        description="Duration of conservative care (PT, NSAIDs, rest) completed in weeks (0 if none)."
    )
    prior_imaging_completed: bool = Field(
        ...,
        description="Whether preliminary diagnostic imaging (e.g. X-ray) was already performed."
    )
    has_physician_referral: bool = Field(
        ...,
        description="Whether a formal referring physician/specialist order is documented."
    )
    is_emergency: bool = Field(
        ...,
        description="Whether this represents an acute, emergency or life-threatening situation."
    )


class PriorAuthDecision(BaseDomainOutput):
    """
    Deterministic clinical coverage outcome computed via Zen Engine DMN decision table.
    """
    decision: Literal["AUTO_APPROVED", "PEER_TO_PEER_REVIEW", "DENIED"] = Field(
        ...,
        description="Clinical authorization decision."
    )
    copay_amount: float = Field(
        ...,
        ge=0.0,
        description="Estimated patient copayment in USD."
    )
    audit_reason: str = Field(
        ...,
        description="Clinical policy rationale explaining the deterministic guideline match."
    )
