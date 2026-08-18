"""
Example 07: Executive Dinner with Advance VP Approval
Tests DMN rule 3: amount > 75.0 and is_preapproved == true -> AUTO_APPROVED.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from main import display_pipeline_result
from pipeline import run_neuro_symbolic_pipeline

RAW_TEXT = (
    "Hosted executive dinner for key enterprise client. Total came out to $240.00. "
    "I received advance pre-approval from the VP of Sales. Detailed itemized bill attached."
)

if __name__ == "__main__":
    print("Running Example 07: Executive Dinner with Advance VP Approval...")
    result = run_neuro_symbolic_pipeline(RAW_TEXT)
    display_pipeline_result(result)
