"""
core package
Generalized Neuro-Symbolic Meta-Engine components.
"""

from core.engine import GenericExecutionResult, NeuroSymbolicEngine
from core.introspector import IntrospectedField, JDMSchema, introspect_jdm
from core.neural_extractor import UniversalNeuralExtractor
from core.resilience import ResilienceError, UniversalSanitizer, UniversalValidator
from core.symbolic_engine import UniversalSymbolicEngine

__all__ = [
    "NeuroSymbolicEngine",
    "GenericExecutionResult",
    "introspect_jdm",
    "JDMSchema",
    "IntrospectedField",
    "UniversalNeuralExtractor",
    "UniversalSanitizer",
    "UniversalValidator",
    "UniversalSymbolicEngine",
    "ResilienceError",
]
