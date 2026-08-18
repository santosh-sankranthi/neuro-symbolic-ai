"""
pipeline.py
Production-ready Neuro-Symbolic Pipeline for Domain-Agnostic Processing.

Provides unified runtime execution across:
1. Declarative JDM rule artifacts (via dynamic schema introspection)
2. Registered domain specifications in DomainRegistry (Expense, Healthcare, Insurance, Finance, E-Commerce)
3. Direct single-function helper APIs for backward compatibility.
"""

from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union

from core.engine import GenericExecutionResult, NeuroSymbolicEngine
from core.models import DomainSpec, GenericPipelineResult
from core.registry import DomainRegistry
import domains  # Auto-registers domains in DomainRegistry
from models import ExpenseClaimPayload, PipelineExecutionResult, RuleDecisionResult

DEFAULT_RULES_PATH = Path(__file__).parent / "expense_rules.json"

# Shared global singleton engine instance
_GLOBAL_ENGINE: Optional[NeuroSymbolicEngine] = None


def get_engine(default_model: str = "kimi-k3") -> NeuroSymbolicEngine:
    """Returns the shared singleton instance of the NeuroSymbolicEngine."""
    global _GLOBAL_ENGINE
    if _GLOBAL_ENGINE is None:
        _GLOBAL_ENGINE = NeuroSymbolicEngine(default_model=default_model)
    return _GLOBAL_ENGINE


# ---------------------------------------------------------------------------
# Multi-Domain Pipeline Runner (DomainRegistry-aware)
# ---------------------------------------------------------------------------
def run_domain_pipeline(
    raw_text: str,
    domain_id: str = "expense",
    model: Optional[str] = None
) -> GenericPipelineResult:
    """
    Executes the Neuro-Symbolic pipeline for any registered domain ID.
    """
    engine = get_engine(default_model=model or "kimi-k3")
    spec = DomainRegistry.get(domain_id)

    rules_source = spec.rules_path or spec.rules_dict
    if rules_source is None:
        raise ValueError(f"Domain '{domain_id}' has neither rules_path nor rules_dict configured.")

    generic_res = engine.process(
        text=raw_text,
        rules=rules_source,
        model=model,
        custom_guidelines=spec.extraction_guidelines,
        input_model=spec.input_model
    )

    # Cast extracted payload to domain's input_model if available.
    # A typed contract breach must be loud, not silently degraded to a raw dict.
    extracted_model = generic_res.extracted_payload
    if spec.input_model and isinstance(generic_res.extracted_payload, dict):
        try:
            extracted_model = spec.input_model.model_validate(generic_res.extracted_payload)
        except Exception as e:
            raise ValueError(
                f"Extracted payload failed domain input contract "
                f"'{spec.input_model.__name__}' for domain '{domain_id}': {e}. "
                f"Payload: {generic_res.extracted_payload}"
            ) from e

    # Cast symbolic result to domain's output_model if available
    symbolic_model = generic_res.symbolic_result
    if spec.output_model and isinstance(generic_res.symbolic_result, dict):
        try:
            symbolic_model = spec.output_model.model_validate(generic_res.symbolic_result)
        except Exception as e:
            raise ValueError(
                f"Symbolic result failed domain output contract "
                f"'{spec.output_model.__name__}' for domain '{domain_id}': {e}. "
                f"Result: {generic_res.symbolic_result}"
            ) from e

    return GenericPipelineResult(
        domain_id=spec.domain_id,
        domain_name=spec.name,
        raw_input_text=raw_text,
        extracted_payload=extracted_model,
        symbolic_result=symbolic_model,
        neural_latency_ms=generic_res.neural_latency_ms,
        symbolic_latency_us=generic_res.symbolic_latency_us,
        total_pipeline_latency_ms=generic_res.total_pipeline_latency_ms
    )


# ---------------------------------------------------------------------------
# Backward-Compatible Expense APIs
# ---------------------------------------------------------------------------
def extract_expense_from_text(
    raw_text: str,
    model: Optional[str] = None
) -> Tuple[ExpenseClaimPayload, float]:
    """
    Extracts structured ExpenseClaimPayload from natural language text.
    Maintains exact backward compatibility with models.ExpenseClaimPayload.
    """
    engine = get_engine(default_model=model or "kimi-k3")
    schema = engine.get_schema(DEFAULT_RULES_PATH)

    validated_dict, _, latency_ms = engine.neural_extractor.extract(
        raw_text=raw_text,
        schema=schema,
        model=model
    )

    payload = ExpenseClaimPayload.model_validate(validated_dict)
    return payload, latency_ms


def evaluate_rules(
    payload: Union[ExpenseClaimPayload, Dict[str, Any]],
    rules_path: Union[str, Path] = DEFAULT_RULES_PATH
) -> Tuple[RuleDecisionResult, str]:
    """
    Symbolic evaluation using Zen Engine DMN decision table.
    """
    engine = get_engine()
    input_dict = payload.model_dump() if isinstance(payload, ExpenseClaimPayload) else payload

    result_dict, perf_str = engine.symbolic_engine.evaluate(
        payload=input_dict,
        jdm_source=rules_path
    )

    rule_result = RuleDecisionResult.model_validate(result_dict)
    return rule_result, perf_str


def run_neuro_symbolic_pipeline(
    raw_text: str,
    rules_path: Union[str, Path] = DEFAULT_RULES_PATH,
    model: Optional[str] = None
) -> PipelineExecutionResult:
    """
    Executes the full Neuro-Symbolic workflow for expense processing.
    """
    engine = get_engine(default_model=model or "kimi-k3")
    generic_res: GenericExecutionResult = engine.process(
        text=raw_text,
        rules=rules_path,
        model=model
    )

    return PipelineExecutionResult(
        raw_input_text=generic_res.raw_input_text,
        extracted_payload=ExpenseClaimPayload.model_validate(generic_res.extracted_payload),
        symbolic_result=RuleDecisionResult.model_validate(generic_res.symbolic_result),
        neural_latency_ms=generic_res.neural_latency_ms,
        symbolic_latency_us=generic_res.symbolic_latency_us,
        total_pipeline_latency_ms=generic_res.total_pipeline_latency_ms
    )


def run_generic_pipeline(
    raw_text: str,
    rules_path: Union[str, Path],
    model: Optional[str] = None
) -> GenericExecutionResult:
    """
    Executes the generalized pipeline on ANY domain rule artifact.
    """
    engine = get_engine(default_model=model or "kimi-k3")
    return engine.process(text=raw_text, rules=rules_path, model=model)
