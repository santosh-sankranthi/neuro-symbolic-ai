"""
Example 02: Linguistic Negation & Lost Receipt Handling
Tests neural identification of negation/loss of receipt triggering symbolic rejection.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from main import display_pipeline_result
from pipeline import run_neuro_symbolic_pipeline

RAW_TEXT = (
    "I thought I kept the receipt in my bag, but when I looked for it, "
    "it was completely gone. Lunch with prospective client came out to $42.00. "
    "Manager did not pre-approve."
)

if __name__ == "__main__":
    print("Running Example 02: Negation & Lost Receipt...")
    result = run_neuro_symbolic_pipeline(RAW_TEXT)
    display_pipeline_result(result)
