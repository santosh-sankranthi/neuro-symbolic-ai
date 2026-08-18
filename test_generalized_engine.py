"""
test_generalized_engine.py
Multi-Domain Verification Test Suite for the 100% Generalized Neuro-Symbolic Meta-Engine.

Executes 3 completely distinct business domains through the exact same engine instance
with ZERO domain-specific code:
1. Corporate Expense Claims (domains/expense_rules.json)
2. Automated Loan Underwriting (domains/loan_underwriting_rules.json)
3. Emergency Room Medical Triage (domains/medical_triage_rules.json)
"""

import sys
from pathlib import Path

from core.engine import NeuroSymbolicEngine
from main import display_generic_result

MULTI_DOMAIN_CASES = [
    {
        "domain_id": "EXPENSE",
        "domain_name": "Corporate Expense Claim Approval",
        "rules_path": "domains/expense_rules.json",
        "text": (
            "Submitting claim for yesterday's client dinner at Bistro Roma. "
            "Total came out to $62.50. I have uploaded the itemized PDF receipt. "
            "This was not pre-approved."
        ),
        "expected_decision_field": "decision",
        "expected_decision_value": "AUTO_APPROVED"
    },
    {
        "domain_id": "LENDING",
        "domain_name": "Automated Personal Loan Underwriting",
        "rules_path": "domains/loan_underwriting_rules.json",
        "text": (
            "Loan application review: Applicant has a confirmed annual gross income of $115,000.00. "
            "Credit bureau reports a FICO score of 745 and an aggregate debt-to-income ratio of 26.0%. "
            "The applicant has zero bankruptcies on record."
        ),
        "expected_decision_field": "decision",
        "expected_decision_value": "INSTANT_APPROVAL"
    },
    {
        "domain_id": "TRIAGE",
        "domain_name": "Emergency Room Clinical Triage",
        "rules_path": "domains/medical_triage_rules.json",
        "text": (
            "Emergency Department Intake: 58-year-old patient presents conscious and alert. "
            "Vitals measured: heart rate 145 bpm, pulse oximetry SpO2 88% on ambient air, "
            "systolic blood pressure 135 mmHg. Patient is experiencing severe crushing chest pain."
        ),
        "expected_decision_field": "triage_level",
        "expected_decision_value": "LEVEL_2_EMERGENT"
    }
]


def print_banner(text: str, char: str = "=", length: int = 86):
    print("\n" + char * length)
    print(f" {text}")
    print(char * length)


def run_multi_domain_suite(model: str = "kimi-k3"):
    print_banner("UNIVERSAL NEURO-SYMBOLIC META-ENGINE MULTI-DOMAIN TEST SUITE", "═")
    print(f"Target Model: {model} | Total Domains Tested: {len(MULTI_DOMAIN_CASES)}\n")

    engine = NeuroSymbolicEngine(default_model=model)
    passed = 0
    total = len(MULTI_DOMAIN_CASES)

    for idx, tc in enumerate(MULTI_DOMAIN_CASES, 1):
        print_banner(f"Domain [{idx}/{total}]: {tc['domain_name']} ({tc['domain_id']})", "─")
        print(f"📁 Rule Artifact: {tc['rules_path']}")
        print(f"📥 Input Text: \"{tc['text']}\"\n")

        result = engine.process(text=tc["text"], rules=tc["rules_path"])
        display_generic_result(result)

        dec_val = result.symbolic_result.get(tc["expected_decision_field"])
        matched = dec_val == tc["expected_decision_value"]

        if matched:
            passed += 1
            print(f"✅ RESULT: PASS (Matched expected {tc['expected_decision_field']}='{tc['expected_decision_value']}')")
        else:
            print(f"❌ RESULT: FAIL (Expected '{tc['expected_decision_value']}', Got '{dec_val}')")

    print_banner(f"MULTI-DOMAIN SCORECARD: {passed}/{total} DOMAINS PASSED ({passed/total*100:.0f}%)", "═")
    return passed == total


if __name__ == "__main__":
    model_override = sys.argv[1] if len(sys.argv) > 1 else "kimi-k3"
    success = run_multi_domain_suite(model=model_override)
    sys.exit(0 if success else 1)
