"""
core/resilience.py
Universal Resilience & Sanitization Layer.

Acts as the security, validation, and error-recovery bridge between the
probabilistic Neural perception layer (LLM) and the deterministic Symbolic
execution layer (Zen Engine DMN).

Features:
- Regex-based markdown code-block and preamble/postamble stripping.
- Robust JSON extraction from unstructured LLM stream.
- Automatic type coercion (string numbers to floats/ints, string booleans to bools).
- Dynamic schema validation against introspected Pydantic models.
- Prompt injection trapping & unneeded key elimination.
"""

import json
import math
import re
from typing import Any, Dict, Optional, Tuple, Type, Union

from pydantic import BaseModel, ValidationError

from core.introspector import JDMSchema


class ResilienceError(Exception):
    """Raised when the resilience layer fails to sanitize or validate payload."""
    pass


class UniversalSanitizer:
    """Provides universal text cleaning and JSON extraction methods."""

    @staticmethod
    def extract_clean_json_str(raw_text: str) -> str:
        """
        Extracts pure JSON string from raw LLM response text,
        handling markdown blocks, preambles, and postambles.
        """
        cleaned = raw_text.strip()

        # 1. Match markdown code blocks ```json ... ``` or ``` ... ```
        block_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned, re.IGNORECASE)
        if block_match:
            cleaned = block_match.group(1).strip()

        # 2. If text has conversational preamble before JSON (e.g. "Here is your JSON: {...}")
        # find first '{' and last '}'
        first_brace = cleaned.find("{")
        last_brace = cleaned.rfind("}")
        if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
            cleaned = cleaned[first_brace:last_brace + 1].strip()

        return cleaned

    @staticmethod
    def _coerce_numeric_string(val: str, key: str, target_type: Type) -> Any:
        """
        Coerces a string to a number using strict-parse-first semantics.

        - Normalizes Unicode minus (U+2212) to ASCII '-' (prevents sign flips).
        - Strips only known decorations: currency symbols, thousands separators,
          whitespace (never arbitrary characters).
        - Handles k/K/m/M magnitude suffixes ("75k" -> 75000).
        - Uses Python's native float() parsing, so scientific notation
          ("1e6", "2.5E3") is preserved correctly.
        - If the cleaned string is not a valid number, the ORIGINAL value is
          returned unchanged so downstream Pydantic validation rejects it,
          instead of synthesizing a garbage number ("12abc34" -> 1234).
        """
        val_str = val.strip().lower().replace("−", "-")
        multiplier = 1.0
        if val_str.endswith("k") and not val_str.endswith("ok"):
            multiplier = 1000.0
            val_str = val_str[:-1]
        elif val_str.endswith("m"):
            multiplier = 1000000.0
            val_str = val_str[:-1]

        # Strip only currency symbols, thousands separators, and whitespace
        clean_num_str = re.sub(r"[$€£¥,\s]", "", val_str)
        try:
            num = float(clean_num_str) * multiplier
        except (ValueError, TypeError):
            return val  # Not a number: let schema validation reject it
        return num if target_type is float else int(num)

    @staticmethod
    def coerce_primitive_types(data: Dict[str, Any], schema: JDMSchema) -> Dict[str, Any]:
        """
        Performs resilient type coercion on dictionary values matching the schema's field definitions.
        (e.g., "$75.00" -> 75.0, "true" -> True, etc.)
        """
        coerced = {}
        field_map = {inp.field_name: inp for inp in schema.inputs}

        for key, val in data.items():
            if key not in field_map:
                # Discard unknown / injected keys
                continue

            field_info = field_map[key]
            target_type = field_info.inferred_type

            # Coerce booleans
            if target_type is bool:
                if isinstance(val, str):
                    coerced[key] = val.strip().lower() in ("true", "1", "yes", "t")
                elif isinstance(val, (int, float)):
                    coerced[key] = bool(val)
                else:
                    coerced[key] = bool(val)

            # Coerce numbers (float / int)
            elif target_type in (float, int):
                if isinstance(val, bool):
                    # A JSON boolean is never a legitimate numeric quantity
                    # (prevents amount=true -> 1.0 type-confusion).
                    raise ResilienceError(
                        f"Boolean value supplied for numeric field '{key}': {val}"
                    )
                elif isinstance(val, str):
                    coerced[key] = UniversalSanitizer._coerce_numeric_string(
                        val, key, target_type
                    )
                else:
                    try:
                        coerced[key] = float(val) if target_type is float else int(val)
                    except (ValueError, TypeError):
                        coerced[key] = val

            # Coerce strings
            elif target_type is str:
                coerced[key] = str(val).strip()

            else:
                coerced[key] = val

        return coerced


class UniversalValidator:
    """Validates and sanitizes raw LLM output against a dynamic JDMSchema."""

    def __init__(self, schema: JDMSchema):
        self.schema = schema
        self.sanitizer = UniversalSanitizer()

    def validate_and_sanitize(self, raw_llm_output: str) -> Tuple[Dict[str, Any], BaseModel]:
        """
        Sanitizes raw text, parses JSON, applies resilient type coercion,
        and validates against the dynamic Pydantic model.

        Returns:
            Tuple of (cleaned_dict, validated_pydantic_instance)
        """
        if not raw_llm_output or not raw_llm_output.strip():
            raise ResilienceError("Neural layer returned empty response.")

        clean_json_str = self.sanitizer.extract_clean_json_str(raw_llm_output)

        try:
            raw_dict = json.loads(clean_json_str)
        except json.JSONDecodeError as e:
            raise ResilienceError(
                f"Failed to parse JSON from neural response.\n"
                f"Raw Response: {raw_llm_output}\n"
                f"Cleaned Candidate: {clean_json_str}\n"
                f"Error: {e}"
            ) from e

        if not isinstance(raw_dict, dict):
            raise ResilienceError(f"Expected JSON object (dict), received {type(raw_dict).__name__}")

        # Apply resilient coercion
        coerced_dict = self.sanitizer.coerce_primitive_types(raw_dict, self.schema)

        # Reject non-finite numbers: Python's json.loads accepts NaN/Infinity
        # literals and Pydantic admits them as floats, but the symbolic engine
        # cannot evaluate them and would raise an uncaught exception.
        for k, v in coerced_dict.items():
            if isinstance(v, float) and not math.isfinite(v):
                raise ResilienceError(
                    f"Non-finite numeric value for field '{k}': {v}. "
                    f"NaN and Infinity are not admissible decision inputs."
                )

        # Validate through dynamic Pydantic model
        try:
            validated_model = self.schema.pydantic_model.model_validate(coerced_dict)
        except ValidationError as e:
            raise ResilienceError(
                f"Schema validation failed for dynamic model '{self.schema.model_name}'.\n"
                f"Coerced Data: {coerced_dict}\n"
                f"Validation Errors: {e}"
            ) from e

        return validated_model.model_dump(), validated_model
