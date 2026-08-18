"""
core/symbolic_engine.py
Universal Symbolic Decision Engine.

Domain-blind evaluator for Zen Engine (Gorules) JDM decision graphs.
Handles in-memory compilation, caching, sub-millisecond FEEL rule evaluation,
and explainable audit outcome extraction.
"""

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Optional, Tuple, Union

import zen


class UniversalSymbolicEngine:
    """Domain-agnostic symbolic rule evaluator using Zen Engine."""

    def __init__(self):
        self.engine = zen.ZenEngine()
        self._compiled_cache: Dict[str, Any] = {}

    def _get_cache_key(self, jdm_source: Union[str, Path, Dict[str, Any]]) -> Tuple[str, Dict[str, Any]]:
        """Generates a stable cache key for a JDM graph."""
        if isinstance(jdm_source, (str, Path)):
            path_obj = Path(jdm_source)
            if not path_obj.exists():
                raise FileNotFoundError(f"JDM rule file not found: {jdm_source}")
            with open(path_obj, "r", encoding="utf-8") as f:
                jdm_dict = json.load(f)
            cache_key = f"file:{path_obj.resolve()}:{path_obj.stat().st_mtime}"
        else:
            jdm_dict = jdm_source
            serialized = json.dumps(jdm_dict, sort_keys=True)
            cache_key = f"dict:{hashlib.sha256(serialized.encode('utf-8')).hexdigest()}"
        return cache_key, jdm_dict

    def get_or_compile_decision(self, jdm_source: Union[str, Path, Dict[str, Any]]) -> Any:
        """Loads and compiles a JDM graph into Zen Engine, caching in memory."""
        cache_key, jdm_dict = self._get_cache_key(jdm_source)
        if cache_key not in self._compiled_cache:
            self._compiled_cache[cache_key] = self.engine.create_decision(jdm_dict)
        return self._compiled_cache[cache_key]

    def evaluate(
        self,
        payload: Dict[str, Any],
        jdm_source: Union[str, Path, Dict[str, Any]]
    ) -> Tuple[Dict[str, Any], str]:
        """
        Symbolically evaluates payload against the JDM decision model.

        Returns:
            Tuple of (result_dict, symbolic_latency_str)
        """
        decision_model = self.get_or_compile_decision(jdm_source)
        evaluation_response = decision_model.evaluate(payload)

        result_data = evaluation_response.get("result", {})
        performance_str = evaluation_response.get("performance", "0µs")

        return result_data, performance_str
