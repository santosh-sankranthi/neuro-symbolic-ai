"""
examples/run_all_examples.py
Comprehensive Edge-Case Testing & Demonstration Runner for the Neuro-Symbolic Pipeline.

Loads 10 complex edge-case scenarios from scenarios.json, executes each through the
Neuro-Symbolic architecture, and verifies both neural extraction accuracy and
symbolic DMN decision outcomes.

Usage:
    python examples/run_all_examples.py
    python examples/run_all_examples.py --id EDGE-01
    python examples/run_all_examples.py --model kimi-k3
"""

import argparse
import json
import sys
from pathlib import Path

# Add project root to path for imports
ROOT_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT_DIR))

from pipeline import run_neuro_symbolic_pipeline


def print_banner(text: str, char: str = "=", length: int = 86):
    print("\n" + char * length)
    print(f" {text}")
    print(char * length)


def run_scenarios(scenario_id: str = None, model: str = None):
    scenarios_file = Path(__file__).parent / "scenarios.json"
    with open(scenarios_file, "r", encoding="utf-8") as f:
        scenarios = json.load(f)

    if scenario_id:
        scenarios = [s for s in scenarios if s["id"].upper() == scenario_id.upper()]
        if not scenarios:
            print(f"❌ Error: Scenario '{scenario_id}' not found in scenarios.json")
            sys.exit(1)

    print_banner("10 COMPLEX EDGE-CASE NEURO-SYMBOLIC TEST SUITE", "═")
    print(f"Target Model: {model or 'kimi-k3'} | Total Scenarios: {len(scenarios)}\n")

    passed_count = 0
    total_count = len(scenarios)

    for idx, sc in enumerate(scenarios, 1):
        print_banner(f"[{idx}/{total_count}] {sc['id']}: {sc['name']} ({sc['category']})", "─")
        print(f"📌 CHALLENGE: {sc['description']}\n")
        print(f"📥 UNSTRUCTURED EMPLOYEE MESSAGE:")
        print(f"   \"{sc['raw_text']}\"\n")

        print("🧠 [1/2] NEURAL EXTRACTION (OpenCode Go LLM -> Pydantic Schema)")
        result = run_neuro_symbolic_pipeline(sc["raw_text"], model=model)
        p = result.extracted_payload

        print(f"   ├── Expense Type:         {p.expense_type} (Expected: {sc['expected_payload']['expense_type']})")
        print(f"   ├── Amount (USD):         ${p.amount:.2f} (Expected: ${sc['expected_payload']['amount']:.2f})")
        print(f"   ├── Has Itemized Receipt: {p.has_itemized_receipt} (Expected: {sc['expected_payload']['has_itemized_receipt']})")
        print(f"   ├── Is Pre-Approved:      {p.is_preapproved} (Expected: {sc['expected_payload']['is_preapproved']})")
        print(f"   └── Neural Latency:       {result.neural_latency_ms:.1f} ms\n")

        print("📐 [2/2] SYMBOLIC DMN EVALUATION (Zen Engine Decision Table)")
        s = result.symbolic_result
        print(f"   ├── Policy Decision:      {s.decision} (Expected: {sc['expected_decision']})")
        print(f"   ├── Reimbursement Ratio:  {s.reimbursement_ratio * 100:.0f}% (Expected: {sc['expected_ratio'] * 100:.0f}%)")
        print(f"   ├── Audit Rationale:      \"{s.audit_reason}\"")
        print(f"   └── Symbolic Latency:     {result.symbolic_latency_us} (Deterministic sub-millisecond)")

        # Verify assertions
        type_ok = p.expense_type == sc["expected_payload"]["expense_type"]
        amount_ok = abs(p.amount - sc["expected_payload"]["amount"]) < 0.01
        receipt_ok = p.has_itemized_receipt == sc["expected_payload"]["has_itemized_receipt"]
        preapp_ok = p.is_preapproved == sc["expected_payload"]["is_preapproved"]
        decision_ok = s.decision == sc["expected_decision"]
        ratio_ok = abs(s.reimbursement_ratio - sc["expected_ratio"]) < 0.01

        neural_pass = type_ok and amount_ok and receipt_ok and preapp_ok
        symbolic_pass = decision_ok and ratio_ok
        all_pass = neural_pass and symbolic_pass

        if all_pass:
            passed_count += 1
            print(f"\n   ✅ STATUS: PASS (Both Neural Extraction and Symbolic Decision Matched Expected Ground Truth)")
        else:
            failed_parts = []
            if not neural_pass:
                failed_parts.append("Neural Extraction Mismatch")
            if not symbolic_pass:
                failed_parts.append("Symbolic Decision Mismatch")
            print(f"\n   ❌ STATUS: FAIL ({', '.join(failed_parts)})")

        print(f"   ⏱️  Total Pipeline Latency: {result.total_pipeline_latency_ms:.1f} ms")

    print_banner(f"FINAL SCORECARD: {passed_count}/{total_count} SCENARIOS PASSED ({passed_count/total_count*100:.0f}%)", "═")
    return passed_count == total_count


def main():
    parser = argparse.ArgumentParser(
        description="Run the 10 Complex Neuro-Symbolic Edge Cases"
    )
    parser.add_argument(
        "--id",
        type=str,
        default=None,
        help="Run a specific scenario by ID (e.g. EDGE-01, EDGE-08)."
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Specify model override (e.g. kimi-k3, deepseek-v4-pro)."
    )

    args = parser.parse_args()
    success = run_scenarios(scenario_id=args.id, model=args.model)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
