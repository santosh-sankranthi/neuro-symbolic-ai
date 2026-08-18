"""
core/registry.py
Domain Registry for managing, discovering, and querying registered business domains.
"""

from typing import Dict, List, Optional
from core.models import DomainSpec


class DomainRegistry:
    """
    Central registry for Neuro-Symbolic business domains.
    """
    _DOMAINS: Dict[str, DomainSpec] = {}

    @classmethod
    def register(cls, domain: DomainSpec) -> DomainSpec:
        """
        Registers a new domain specification.
        """
        cls._DOMAINS[domain.domain_id.lower()] = domain
        return domain

    @classmethod
    def get(cls, domain_id: str) -> DomainSpec:
        """
        Retrieves a registered domain by ID.
        """
        key = domain_id.lower()
        if key not in cls._DOMAINS:
            available = ", ".join(sorted(cls._DOMAINS.keys()))
            raise KeyError(
                f"Domain '{domain_id}' is not registered. Available domains: [{available}]"
            )
        return cls._DOMAINS[key]

    @classmethod
    def has_domain(cls, domain_id: str) -> bool:
        """
        Checks whether a domain ID is registered.
        """
        return domain_id.lower() in cls._DOMAINS

    @classmethod
    def list_domains(cls) -> List[DomainSpec]:
        """
        Returns all registered DomainSpec instances.
        """
        return list(cls._DOMAINS.values())

    @classmethod
    def list_domain_ids(cls) -> List[str]:
        """
        Returns a list of all registered domain IDs.
        """
        return sorted(list(cls._DOMAINS.keys()))

    @classmethod
    def clear(cls) -> None:
        """
        Clears all registered domains (useful for testing).
        """
        cls._DOMAINS.clear()
