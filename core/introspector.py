"""
core/introspector.py
Dynamic JDM (JSON Decision Model) Introspector & Schema Synthesizer.

Analyzes arbitrary Zen Engine decision tables / graphs, discovers input/output
specifications, infers type constraints, and synthesizes dynamic Pydantic models
and JSON schemas on the fly with zero hardcoding.
"""

import enum
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple, Type, Union

from pydantic import BaseModel, Field, create_model


class IntrospectedField:
    """Represents a discovered variable from a JDM decision model."""
    def __init__(
        self,
        field_id: str,
        name: str,
        field_name: str,
        inferred_type: Type,
        description: str,
        allowed_values: Optional[List[str]] = None,
        default_value: Any = None,
        ge: Optional[float] = None
    ):
        self.field_id = field_id
        self.name = name
        self.field_name = field_name
        self.inferred_type = inferred_type
        self.description = description
        self.allowed_values = allowed_values or []
        self.default_value = default_value
        self.ge = ge

    def to_pydantic_field_def(self) -> Tuple[Type, Any]:
        """Returns (Type, FieldInfo) tuple suitable for pydantic.create_model."""
        desc = self.description
        if self.allowed_values:
            desc += f" (Allowed values: {', '.join(self.allowed_values)})"

        constraints: Dict[str, Any] = {}
        if self.ge is not None:
            constraints["ge"] = self.ge

        if self.default_value is not None and self.default_value != "":
            return (self.inferred_type, Field(default=self.default_value, description=desc, **constraints))
        return (self.inferred_type, Field(..., description=desc, **constraints))


class JDMSchema:
    """Holds introspected metadata, dynamic Pydantic model, and JSON schema."""
    def __init__(
        self,
        model_name: str,
        inputs: List[IntrospectedField],
        outputs: List[IntrospectedField],
        pydantic_model: Type[BaseModel],
        json_schema: Dict[str, Any],
        raw_jdm: Dict[str, Any]
    ):
        self.model_name = model_name
        self.inputs = inputs
        self.outputs = outputs
        self.pydantic_model = pydantic_model
        self.json_schema = json_schema
        self.raw_jdm = raw_jdm

    def generate_extraction_instructions(self) -> str:
        """Generates clear, human-readable extraction instructions for LLM prompting."""
        lines = []
        for inp in self.inputs:
            type_str = getattr(inp.inferred_type, "__name__", str(inp.inferred_type))
            if inp.allowed_values:
                all_cats = list(inp.allowed_values)
                if "OTHER" not in all_cats:
                    all_cats.append("OTHER")
                enum_str = f"Specific categories: {', '.join([repr(v) for v in all_cats])}. Choose the closest category or 'OTHER' if miscellaneous/unlisted."
                lines.append(f"- '{inp.field_name}' ({type_str}): {inp.name}. {enum_str}")
            elif inp.inferred_type in (int, float):
                lines.append(f"- '{inp.field_name}' (number): {inp.name}. Numeric value.")
            elif inp.inferred_type is bool:
                lines.append(f"- '{inp.field_name}' (boolean): {inp.name}. Must be true or false.")
            else:
                lines.append(f"- '{inp.field_name}' ({type_str}): {inp.name}.")
        return "\n".join(lines)


# A plain JDM input field is a simple identifier/path (e.g. "amount", "customer.tier").
# Anything else (e.g. "(monthly_debt * 12) / annual_income") is a FEEL expression
# that Zen evaluates at runtime — such columns must NOT be extraction targets;
# instead their atomic variables are what the LLM must extract.
_PLAIN_FIELD_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*$")
_IDENTIFIER_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

# FEEL keywords and common built-in function names that may appear in expressions
# but are not extractable business variables.
_FEEL_KEYWORDS = {
    "true", "false", "null", "and", "or", "not", "if", "then", "else", "for",
    "in", "some", "every", "function", "between", "instance", "of", "satisfies",
    "sum", "min", "max", "avg", "mean", "count", "abs", "round", "floor",
    "ceiling", "sqrt", "string", "number", "date", "time", "duration", "list",
}


def _is_expression_field(field_name: str) -> bool:
    """Detects whether a JDM input 'field' is a FEEL expression rather than a plain path."""
    return not bool(_PLAIN_FIELD_PATTERN.match(field_name or ""))


def _extract_expression_identifiers(expression: str) -> List[str]:
    """Extracts atomic variable identifiers from a FEEL expression, in order."""
    identifiers = []
    for token in _IDENTIFIER_PATTERN.findall(expression):
        if token.lower() in _FEEL_KEYWORDS:
            continue
        if token not in identifiers:
            identifiers.append(token)
    return identifiers


def _infer_non_negative(rule_values: List[str]) -> bool:
    """
    Infers a ge=0 constraint for a numeric field when every numeric constant
    observed in its rule cells is non-negative (i.e. the domain's thresholds
    never acknowledge negative quantities).
    """
    constants: List[float] = []
    for v in rule_values:
        if not v or not v.strip() or v.strip() == "-":
            continue
        for num_str in re.findall(r"-?\d+(?:\.\d+)?", v):
            try:
                constants.append(float(num_str))
            except ValueError:
                pass
    return bool(constants) and all(c >= 0 for c in constants)


def _infer_type_from_rule_values(values: List[str]) -> Tuple[Type, List[str]]:
    """
    Infers Python type and possible enum values by examining the FEEL expressions in rule cells.
    """
    non_empty = [v.strip() for v in values if v and v.strip() and v.strip() != "-"]
    if not non_empty:
        return str, []

    # Check for boolean expressions
    bool_values = {"true", "false", "true, false", "false, true"}
    if all(v.lower() in bool_values for v in non_empty):
        return bool, []

    # Check for numeric expressions (<, >, <=, >=, numbers)
    numeric_pattern = re.compile(r"^(?:[<>]=?|\.\.)?\s*-?\d+(?:\.\d+)?(?:\s*(?:[<>]=?|\.\.)\s*-?\d+(?:\.\d+)?)?$")
    if all(numeric_pattern.match(v) or v.replace(".", "", 1).isdigit() for v in non_empty):
        # Check if float or int
        if any("." in v for v in non_empty):
            return float, []
        return float, []  # Use float for general numeric resilience

    # Check for string literals / enums (e.g. '"MEAL"', '"FLIGHT", "HOTEL"')
    string_literal_pattern = re.compile(r'"([^"]+)"')
    all_literals: Set[str] = set()
    has_string_literals = False

    for v in non_empty:
        matches = string_literal_pattern.findall(v)
        if matches:
            has_string_literals = True
            for m in matches:
                all_literals.add(m)

    if has_string_literals:
        return str, sorted(list(all_literals))

    return str, []


def introspect_jdm(
    jdm_source: Union[str, Path, Dict[str, Any]],
    input_model: Optional[Type[BaseModel]] = None
) -> JDMSchema:
    """
    Parses any JDM decision model graph and dynamically generates its schema and Pydantic model.
    If an explicit input_model (Pydantic model) is provided, uses it directly.
    """
    if isinstance(jdm_source, (str, Path)):
        file_path = Path(jdm_source)
        if not file_path.exists():
            raise FileNotFoundError(f"JDM rule file not found: {jdm_source}")
        with open(file_path, "r", encoding="utf-8") as f:
            jdm_dict = json.load(f)
        clean_stem = re.sub(r"[_.-]?rules$", "", file_path.stem, flags=re.IGNORECASE)
        model_name = "".join(w.capitalize() for w in re.split(r"[_\-\s]+", clean_stem) if w) + "Claim"
    else:
        jdm_dict = jdm_source
        model_name = "DynamicDecisionClaim"

    if input_model is not None:
        import typing
        introspected_inputs = []
        for field_name, f_info in input_model.model_fields.items():
            raw_annotation = f_info.annotation or str
            origin = typing.get_origin(raw_annotation)
            allowed_vals = []
            if origin is typing.Literal:
                allowed_vals = [str(a) for a in typing.get_args(raw_annotation)]
                field_type = str
            elif isinstance(raw_annotation, type) and issubclass(raw_annotation, enum.Enum):
                allowed_vals = [str(e.value) for e in raw_annotation]
                field_type = str
            elif origin is typing.Union:
                # e.g. Optional[float]
                args = [a for a in typing.get_args(raw_annotation) if a is not type(None)]
                field_type = args[0] if args else str
            else:
                field_type = raw_annotation

            desc = f_info.description or f"{field_name} input."
            introspected_inputs.append(
                IntrospectedField(
                    field_id=field_name,
                    name=f_info.title or field_name.replace("_", " ").title(),
                    field_name=field_name,
                    inferred_type=field_type,
                    description=desc,
                    allowed_values=allowed_vals,
                    default_value=f_info.default if f_info.default is not ... else None
                )
            )

        return JDMSchema(
            model_name=input_model.__name__,
            inputs=introspected_inputs,
            outputs=[],
            pydantic_model=input_model,
            json_schema=input_model.model_json_schema(),
            raw_jdm=jdm_dict
        )

    nodes = jdm_dict.get("nodes", [])
    
    # Locate decision table nodes
    decision_tables = [n for n in nodes if n.get("type") in ("decisionTableNode", "decisionTable")]
    if not decision_tables:
        raise ValueError("JDM artifact does not contain any decisionTableNode.")

    # Gather inputs and outputs across decision tables
    introspected_inputs: List[IntrospectedField] = []
    introspected_outputs: List[IntrospectedField] = []

    # Map field name to field object
    seen_input_fields: Set[str] = set()

    for dt in decision_tables:
        content = dt.get("content", {})
        inputs_def = content.get("inputs", [])
        outputs_def = content.get("outputs", [])
        rules = content.get("rules", [])

        # Process inputs
        for inp in inputs_def:
            field_id = inp.get("id")
            field_name = inp.get("field") or field_id
            name = inp.get("name") or field_name
            default_val = inp.get("defaultValue")

            # Collect all rule values for this input column to infer type
            rule_values = [r.get(field_id, "") for r in rules if field_id in r]
            inferred_type, allowed_values = _infer_type_from_rule_values(rule_values)

            if _is_expression_field(field_name):
                # FEEL computed input (e.g. "(monthly_debt * 12) / annual_income"):
                # Zen evaluates the expression at runtime, so the LLM must extract
                # the expression's atomic variables, not the expression itself.
                atomic_vars = _extract_expression_identifiers(field_name)
                for var in atomic_vars:
                    if var in seen_input_fields:
                        continue
                    seen_input_fields.add(var)
                    introspected_inputs.append(
                        IntrospectedField(
                            field_id=f"{field_id}__{var}",
                            name=f"{var} (feeds computed input '{field_name}')",
                            field_name=var,
                            inferred_type=float,
                            description=(
                                f"Raw numeric attribute '{var}' extracted from natural language text; "
                                f"feeds the computed rule input '{field_name}'."
                            ),
                            allowed_values=[],
                            default_value=None,
                            ge=0.0 if _infer_non_negative(rule_values) else None
                        )
                    )
                continue

            if field_name in seen_input_fields:
                continue
            seen_input_fields.add(field_name)

            desc = f"{name} input attribute extracted from natural language text."
            introspected_inputs.append(
                IntrospectedField(
                    field_id=field_id,
                    name=name,
                    field_name=field_name,
                    inferred_type=inferred_type,
                    description=desc,
                    allowed_values=allowed_values,
                    default_value=default_val,
                    ge=0.0 if (
                        inferred_type in (int, float)
                        and _infer_non_negative(rule_values)
                    ) else None
                )
            )

        # Process outputs
        for out in outputs_def:
            field_id = out.get("id")
            field_name = out.get("field") or field_id
            name = out.get("name") or field_name
            default_val = out.get("defaultValue")

            rule_values = [r.get(field_id, "") for r in rules if field_id in r]
            inferred_type, allowed_values = _infer_type_from_rule_values(rule_values)

            introspected_outputs.append(
                IntrospectedField(
                    field_id=field_id,
                    name=name,
                    field_name=field_name,
                    inferred_type=inferred_type,
                    description=f"{name} decision outcome.",
                    allowed_values=allowed_values,
                    default_value=default_val
                )
            )

    # Dynamically build Pydantic model for inputs
    field_definitions: Dict[str, Tuple[Type, Any]] = {}
    for inp in introspected_inputs:
        field_definitions[inp.field_name] = inp.to_pydantic_field_def()

    dynamic_pydantic_model = create_model(
        model_name,
        **field_definitions
    )

    json_schema = dynamic_pydantic_model.model_json_schema()

    return JDMSchema(
        model_name=model_name,
        inputs=introspected_inputs,
        outputs=introspected_outputs,
        pydantic_model=dynamic_pydantic_model,
        json_schema=json_schema,
        raw_jdm=jdm_dict
    )
