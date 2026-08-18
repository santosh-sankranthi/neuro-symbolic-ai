"""
domains/__init__.py
Central auto-registration of all built-in business logic domains into DomainRegistry.
"""

from core.registry import DomainRegistry
from domains.expense import EXPENSE_DOMAIN_SPEC
from domains.healthcare import HEALTHCARE_DOMAIN_SPEC
from domains.insurance import INSURANCE_DOMAIN_SPEC
from domains.finance import FINANCE_DOMAIN_SPEC
from domains.ecommerce import ECOMMERCE_DOMAIN_SPEC

# Register all standard domains
ALL_DOMAINS = [
    EXPENSE_DOMAIN_SPEC,
    HEALTHCARE_DOMAIN_SPEC,
    INSURANCE_DOMAIN_SPEC,
    FINANCE_DOMAIN_SPEC,
    ECOMMERCE_DOMAIN_SPEC,
]

for domain_spec in ALL_DOMAINS:
    DomainRegistry.register(domain_spec)

__all__ = [
    "ALL_DOMAINS",
    "EXPENSE_DOMAIN_SPEC",
    "HEALTHCARE_DOMAIN_SPEC",
    "INSURANCE_DOMAIN_SPEC",
    "FINANCE_DOMAIN_SPEC",
    "ECOMMERCE_DOMAIN_SPEC",
]
