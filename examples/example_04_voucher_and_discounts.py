"""
Example 04: Airline Voucher Discount & Net Billed Amount
Tests extraction of net amount ($900.00) after personal voucher discount rather than gross price ($1,300.00).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from main import display_pipeline_result
from pipeline import run_neuro_symbolic_pipeline

RAW_TEXT = (
    "Booked a round-trip flight for the summit. Gross ticket price was $1,300.00, "
    "but I applied a $400 airline voucher, so total amount charged was $900.00. "
    "Pre-approved by VP and receipt is attached."
)

if __name__ == "__main__":
    print("Running Example 04: Voucher Discount & Net Billed Amount...")
    result = run_neuro_symbolic_pipeline(RAW_TEXT)
    display_pipeline_result(result)
