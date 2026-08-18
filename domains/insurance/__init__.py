"""
domains/insurance/__init__.py
"""

from domains.insurance.models import InsuranceClaimPayload, InsuranceDecisionResult
from domains.insurance.spec import (
    INSURANCE_DOMAIN_SPEC,
    INSURANCE_RULES_PATH,
    INSURANCE_SCENARIOS,
)

__all__ = [
    "InsuranceClaimPayload",
    "InsuranceDecisionResult",
    "INSURANCE_DOMAIN_SPEC",
    "INSURANCE_RULES_PATH",
    "INSURANCE_SCENARIOS",
]
