"""
core/models.py
Domain-agnostic schema abstractions and data models for the Neuro-Symbolic Engine.

Provides:
- BaseDomainInput, BaseDomainOutput base models
- DomainSpec definition for registering arbitrary business domains
- GenericPipelineResult for end-to-end execution records across any domain
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Type, Union
from pydantic import BaseModel, ConfigDict, Field


class BaseDomainInput(BaseModel):
    """Base class for all neural perception layer extracted inputs."""
    model_config = ConfigDict(extra="ignore")


class BaseDomainOutput(BaseModel):
    """Base class for symbolic rule engine outputs."""
    decision: str = Field(
        ...,
        description="Deterministic policy or business decision (e.g. APPROVED, REJECTED, REVIEW)."
    )
    audit_reason: str = Field(
        ...,
        description="Auditable, explainable rationale for the matched rule."
    )
    model_config = ConfigDict(extra="allow")


class DomainSpec(BaseModel):
    """
    Specification for a business domain in the Neuro-Symbolic Framework.
    Encapsulates schema, rule models, extraction guidelines, and test scenarios.
    """
    domain_id: str = Field(
        ...,
        description="Unique identifier for the domain (e.g., 'healthcare', 'insurance', 'expense')."
    )
    name: str = Field(
        ...,
        description="Human-readable title of the domain."
    )
    description: str = Field(
        ...,
        description="Overview of the domain's purpose and context used for LLM perception."
    )
    input_model: Type[BaseModel] = Field(
        ...,
        description="Pydantic class defining structured inputs extracted by the neural layer."
    )
    output_model: Optional[Type[BaseModel]] = Field(
        default=None,
        description="Optional Pydantic class validating outputs computed by the symbolic layer."
    )
    rules_path: Optional[Union[str, Path]] = Field(
        default=None,
        description="File path to the Zen Engine JDM JSON rules definition."
    )
    rules_dict: Optional[Dict[str, Any]] = Field(
        default=None,
        description="In-memory JDM JSON decision graph dictionary (alternative to rules_path)."
    )
    system_prompt_override: Optional[str] = Field(
        default=None,
        description="Optional custom system prompt. If None, auto-generated from schema & guidelines."
    )
    extraction_guidelines: List[str] = Field(
        default_factory=list,
        description="List of domain-specific extraction rules and disambiguation hints."
    )
    sample_scenarios: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Test and demonstration scenarios with raw text and expected outputs."
    )

    model_config = ConfigDict(arbitrary_types_allowed=True)


class GenericPipelineResult(BaseModel):
    """
    Comprehensive record of an end-to-end execution through the Neuro-Symbolic engine.
    """
    domain_id: str
    domain_name: str
    raw_input_text: str
    extracted_payload: Any
    symbolic_result: Any
    neural_latency_ms: float
    symbolic_latency_us: str
    total_pipeline_latency_ms: float

    model_config = ConfigDict(arbitrary_types_allowed=True)
