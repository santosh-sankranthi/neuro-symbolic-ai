"""
Example 09: Informal Verbal Chat vs Formal Approval
Tests semantic disambiguation: casual verbal comment does not count as formal pre-approval.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from main import display_pipeline_result
from pipeline import run_neuro_symbolic_pipeline

RAW_TEXT = (
    "Manager mentioned in casual lunch chat that traveling would be okay, "
    "but no formal travel request was submitted or approved. "
    "Flight booked for $750.00 with full receipt attached."
)

if __name__ == "__main__":
    print("Running Example 09: Informal Verbal Chat vs Formal Approval...")
    result = run_neuro_symbolic_pipeline(RAW_TEXT)
    display_pipeline_result(result)
