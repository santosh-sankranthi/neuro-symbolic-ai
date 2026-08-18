"""
Example 10: Emergency Hardware Accessories (OTHER Category)
Tests non-standard expense categorization under OTHER and evaluates DMN fallback policy.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from main import display_pipeline_result
from pipeline import run_neuro_symbolic_pipeline

RAW_TEXT = (
    "Emergency purchase of HDMI adapters and presentation clicker for $68.00 at airport store. "
    "Receipt attached. Pre-approved by IT lead via email."
)

if __name__ == "__main__":
    print("Running Example 10: Emergency Hardware Accessories...")
    result = run_neuro_symbolic_pipeline(RAW_TEXT)
    display_pipeline_result(result)
