"""
Example 03: Conditional & Unfulfilled Pre-Approval
Tests extraction when pre-approval was offered conditionally but refused when price exceeded limit.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from main import display_pipeline_result
from pipeline import run_neuro_symbolic_pipeline

RAW_TEXT = (
    "My manager said he would pre-approve the flight if it stayed under $800, "
    "but prices surged to $850.00 so he declined prior sign-off. "
    "I bought it anyway and have the e-ticket receipt attached."
)

if __name__ == "__main__":
    print("Running Example 03: Conditional Pre-Approval...")
    result = run_neuro_symbolic_pipeline(RAW_TEXT)
    display_pipeline_result(result)
