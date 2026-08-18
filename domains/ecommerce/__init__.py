"""
domains/ecommerce/__init__.py
"""

from domains.ecommerce.models import CartDiscountPayload, DiscountDecisionResult
from domains.ecommerce.spec import (
    ECOMMERCE_DOMAIN_SPEC,
    ECOMMERCE_RULES_PATH,
    ECOMMERCE_SCENARIOS,
)

__all__ = [
    "CartDiscountPayload",
    "DiscountDecisionResult",
    "ECOMMERCE_DOMAIN_SPEC",
    "ECOMMERCE_RULES_PATH",
    "ECOMMERCE_SCENARIOS",
]
