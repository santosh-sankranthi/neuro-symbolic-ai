"""
Example 05: Credit Card Bank Statement vs Itemized Receipt
Tests compliance check where a credit card statement screenshot is rejected as not being an itemized receipt.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from main import display_pipeline_result
from pipeline import run_neuro_symbolic_pipeline

RAW_TEXT = (
    "Submitting $55.00 for client appetizers. I misplaced the itemized restaurant bill, "
    "but I attached my credit card bank statement screenshot showing the merchant charge. "
    "Not pre-approved."
)

if __name__ == "__main__":
    print("Running Example 05: Bank Statement vs Itemized Receipt...")
    result = run_neuro_symbolic_pipeline(RAW_TEXT)
    display_pipeline_result(result)
