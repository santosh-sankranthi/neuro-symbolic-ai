"""
Example 06: Exact Boundary Value Threshold ($1,000.00 Hotel)
Tests exact inclusive DMN boundary condition (amount <= 1000.0) with pre-approval.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from main import display_pipeline_result
from pipeline import run_neuro_symbolic_pipeline

RAW_TEXT = (
    "Booked a conference hotel room at exactly $1,000.00 flat inclusive of taxes. "
    "Folio receipt attached. Formal VP pre-approval was received in advance."
)

if __name__ == "__main__":
    print("Running Example 06: Exact Boundary Value Threshold...")
    result = run_neuro_symbolic_pipeline(RAW_TEXT)
    display_pipeline_result(result)
