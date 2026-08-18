"""
Example 01: Foreign Currency Conversion and Added Tip Calculation
Tests neural multi-step arithmetic extraction and boundary per-diem matching.
"""
import sys
from pathlib import Path

# Add project root
sys.path.insert(0, str(Path(__file__).parent.parent))
from main import display_pipeline_result
from pipeline import run_neuro_symbolic_pipeline

RAW_TEXT = (
    "Business lunch was €65.00 which converted to $70.00 on my corporate card, "
    "plus I added a $5.00 tip making the final total $75.00. "
    "The itemized restaurant receipt is attached. Not pre-approved."
)

if __name__ == "__main__":
    print("Running Example 01: Foreign Currency & Tip Calculation...")
    result = run_neuro_symbolic_pipeline(RAW_TEXT)
    display_pipeline_result(result)
