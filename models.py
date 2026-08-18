"""
models.py
Data models and schema definitions for the Neuro-Symbolic AI Framework.

Provides:
- Core generic models: BaseDomainInput, BaseDomainOutput, DomainSpec, GenericPipelineResult
- Backward-compatible expense domain models: ExpenseClaimPayload, RuleDecisionResult, PipelineExecutionResult
"""

from typing import Literal, Optional
from pydantic import BaseModel, Field

from core.models import (
    BaseDomainInput,
    BaseDomainOutput,
    DomainSpec,
    GenericPipelineResult,
)
from domains.expense.models import (
    ExpenseClaimPayload,
    ExpenseDecisionResult,
)

# Backward-compatibility alias
RuleDecisionResult = ExpenseDecisionResult


class PipelineExecutionResult(BaseModel):
    """
    Backward-compatible expense pipeline execution result container.
    """
    raw_input_text: str
    extracted_payload: ExpenseClaimPayload
    symbolic_result: RuleDecisionResult
    neural_latency_ms: float
    symbolic_latency_us: str
    total_pipeline_latency_ms: float


__all__ = [
    "BaseDomainInput",
    "BaseDomainOutput",
    "DomainSpec",
    "GenericPipelineResult",
    "ExpenseClaimPayload",
    "ExpenseDecisionResult",
    "RuleDecisionResult",
    "PipelineExecutionResult",
]
