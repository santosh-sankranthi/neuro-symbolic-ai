"""
test_suite.py
Automated Multi-Domain Testing & Validation Suite for the Neuro-Symbolic AI Framework.

Provides:
1. Isolated Deterministic Symbolic Unit Tests (100% offline, covers all 5 domain rule tables)
2. Interactive Multi-Domain Test Runners (Neural Extraction -> Symbolic Execution)
3. Backward-compatible expense test runner
"""

import sys
import unittest
from typing import Any, Dict, List, Optional

from core.registry import DomainRegistry
import domains  # Auto-registers domains
from domains.expense.spec import EXPENSE_SCENARIOS
from domains.healthcare.spec import HEALTHCARE_SCENARIOS
from domains.insurance.spec import INSURANCE_SCENARIOS
from domains.finance.spec import FINANCE_SCENARIOS
from domains.ecommerce.spec import ECOMMERCE_SCENARIOS
from pipeline import get_engine, run_domain_pipeline

# Backward-compatibility alias
TEST_SCENARIOS = EXPENSE_SCENARIOS


def print_banner(text: str, char: str = "=", length: int = 82):
    print("\n" + char * length)
    print(f" {text}")
    print(char * length)


def run_domain_test_suite(domain_id: str = "expense", model: Optional[str] = None) -> bool:
    """
    Executes automated test scenarios for a given domain.
    """
    domain = DomainRegistry.get(domain_id)
    scenarios = domain.sample_scenarios

    print_banner(f"TEST SUITE: {domain.name.upper()} ({domain.domain_id})", "═")
    print(f"Connecting Neural Perception (OpenCode Go) -> Symbolic Logic (Zen Engine DMN)")
    print(f"Target Model: {model or 'kimi-k3'} | Total Scenarios: {len(scenarios)}\n")

    passed_count = 0
    total_count = len(scenarios)

    for idx, test in enumerate(scenarios, 1):
        print_banner(f"Scenario {idx}/{total_count}: {test['name']} ({test['id']})", "-")
        print("📥 INPUT UNSTRUCTURED TEXT:")
        print(f"   \"{test['raw_text']}\"\n")

        print("🧠 [1/2] NEURAL PERCEPTION LAYER (LLM -> Schema)")
        try:
            result = run_domain_pipeline(test["raw_text"], domain_id=domain_id, model=model)
            p = result.extracted_payload
            p_dict = p.model_dump() if hasattr(p, "model_dump") else p

            for k, expected_v in test.get("expected_payload", {}).items():
                actual_v = p_dict.get(k)
                print(f"   ├── {k:<26}: {str(actual_v):<20} (Expected: {expected_v})")
            print(f"   └── Neural Latency            : {result.neural_latency_ms:.1f} ms\n")

            print("📐 [2/2] SYMBOLIC RULE LAYER (Zen Engine DMN Execution)")
            s = result.symbolic_result
            s_dict = s.model_dump() if hasattr(s, "model_dump") else s

            actual_decision = s_dict.get("decision", "")
            expected_decision = test.get("expected_decision", "")
            print(f"   ├── Policy Decision           : {actual_decision:<20} (Expected: {expected_decision})")
            
            if "copay_amount" in s_dict:
                print(f"   ├── Copay Amount              : ${s_dict['copay_amount']:.2f}")
            if "settlement_payout" in s_dict:
                print(f"   ├── Settlement Payout         : ${s_dict['settlement_payout']:.2f}")
            if "approved_interest_rate" in s_dict:
                print(f"   ├── Approved Interest Rate    : {s_dict['approved_interest_rate']}%")
            if "discount_percentage" in s_dict:
                print(f"   ├── Discount Percentage       : {s_dict['discount_percentage']}%")
            if "reimbursement_ratio" in s_dict:
                print(f"   ├── Reimbursement Ratio       : {s_dict['reimbursement_ratio']*100:.0f}%")

            print(f"   ├── Audit Rationale           : \"{s_dict.get('audit_reason', '')}\"")
            print(f"   └── Symbolic Latency          : {result.symbolic_latency_us} (Sub-millisecond)")

            decision_match = actual_decision == expected_decision
            if decision_match:
                passed_count += 1
                print(f"\n   ✅ RESULT: PASS (Decision matched '{expected_decision}')")
            else:
                print(f"\n   ❌ RESULT: FAIL (Expected '{expected_decision}', Got '{actual_decision}')")

            print(f"   ⏱️  Total Pipeline Latency: {result.total_pipeline_latency_ms:.1f} ms")

        except Exception as e:
            print(f"\n   ❌ RESULT: ERROR ({e})")

    print_banner(f"DOMAIN SCORECARD [{domain_id}]: {passed_count}/{total_count} PASSED", "═")
    return passed_count == total_count


def run_multi_domain_suite(model: Optional[str] = None) -> bool:
    """
    Executes automated test suites across all registered business domains.
    """
    all_passed = True
    domain_ids = DomainRegistry.list_domain_ids()

    print_banner("MULTI-DOMAIN NEURO-SYMBOLIC COMPREHENSIVE TEST SUITE", "█")
    print(f"Testing All Registered Domains: {domain_ids}\n")

    results = {}
    for d_id in domain_ids:
        success = run_domain_test_suite(domain_id=d_id, model=model)
        results[d_id] = success
        if not success:
            all_passed = False

    print_banner("OVERALL MULTI-DOMAIN TEST SUMMARY", "█")
    for d_id, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  • {d_id:<16}: {status}")

    return all_passed


def run_interactive_suite() -> bool:
    """
    Legacy wrapper for running expense tests.
    """
    return run_domain_test_suite("expense")


# ---------------------------------------------------------------------------
# Deterministic Unit Tests (All 5 Domains, 100% Offline)
# ---------------------------------------------------------------------------
class MultiDomainSymbolicUnitTests(unittest.TestCase):
    """
    Unit tests directly validating Zen Engine DMN decision tables across all 5 domains in isolation.
    """
    @classmethod
    def setUpClass(cls):
        cls.engine = get_engine()

    # 1. Expense Domain Unit Tests
    def test_expense_missing_receipt(self):
        spec = DomainRegistry.get("expense")
        payload = {"expense_type": "MEAL", "amount": 30.0, "has_itemized_receipt": False, "is_preapproved": True}
        res, _ = self.engine.evaluate_symbolic_rules(payload, spec)
        self.assertEqual(res.decision, "REJECTED")
        self.assertEqual(res.audit_reason, "Missing receipt")

    def test_expense_meal_per_diem(self):
        spec = DomainRegistry.get("expense")
        payload = {"expense_type": "MEAL", "amount": 75.0, "has_itemized_receipt": True, "is_preapproved": False}
        res, _ = self.engine.evaluate_symbolic_rules(payload, spec)
        self.assertEqual(res.decision, "AUTO_APPROVED")
        self.assertEqual(res.reimbursement_ratio, 1.0)

    # 2. Healthcare Domain Unit Tests
    def test_healthcare_emergency_bypass(self):
        spec = DomainRegistry.get("healthcare")
        payload = {
            "patient_age": 25, "requested_procedure": "SURGERY", "conservative_therapy_weeks": 0,
            "prior_imaging_completed": False, "has_physician_referral": False, "is_emergency": True
        }
        res, _ = self.engine.evaluate_symbolic_rules(payload, spec)
        self.assertEqual(res.decision, "AUTO_APPROVED")
        self.assertEqual(res.copay_amount, 0.0)

    def test_healthcare_mri_guidelines(self):
        spec = DomainRegistry.get("healthcare")
        payload_ok = {
            "patient_age": 50, "requested_procedure": "MRI", "conservative_therapy_weeks": 6,
            "prior_imaging_completed": False, "has_physician_referral": True, "is_emergency": False
        }
        res_ok, _ = self.engine.evaluate_symbolic_rules(payload_ok, spec)
        self.assertEqual(res_ok.decision, "AUTO_APPROVED")

        payload_insufficient = {
            "patient_age": 50, "requested_procedure": "MRI", "conservative_therapy_weeks": 3,
            "prior_imaging_completed": False, "has_physician_referral": True, "is_emergency": False
        }
        res_p2p, _ = self.engine.evaluate_symbolic_rules(payload_insufficient, spec)
        self.assertEqual(res_p2p.decision, "PEER_TO_PEER_REVIEW")

    def test_healthcare_surgery_guidelines(self):
        spec = DomainRegistry.get("healthcare")
        payload_surgery = {
            "patient_age": 60, "requested_procedure": "SURGERY", "conservative_therapy_weeks": 14,
            "prior_imaging_completed": True, "has_physician_referral": True, "is_emergency": False
        }
        res_surg, _ = self.engine.evaluate_symbolic_rules(payload_surgery, spec)
        self.assertEqual(res_surg.decision, "AUTO_APPROVED")
        self.assertEqual(res_surg.copay_amount, 250.0)

    # 3. Insurance Domain Unit Tests
    def test_insurance_theft_without_police_report(self):
        spec = DomainRegistry.get("insurance")
        payload = {
            "incident_type": "THEFT", "claimed_loss": 2000.0, "policy_deductible": 500.0,
            "driver_fault_ratio": 0.0, "has_police_report": False, "prior_claims_count": 0
        }
        res, _ = self.engine.evaluate_symbolic_rules(payload, spec)
        self.assertEqual(res.decision, "DENIED")
        self.assertEqual(res.settlement_payout, 0.0)

    def test_insurance_loss_below_deductible(self):
        spec = DomainRegistry.get("insurance")
        payload = {
            "incident_type": "COLLISION", "claimed_loss": 350.0, "policy_deductible": 500.0,
            "driver_fault_ratio": 0.0, "has_police_report": True, "prior_claims_count": 0
        }
        res, _ = self.engine.evaluate_symbolic_rules(payload, spec)
        self.assertEqual(res.decision, "DENIED")
        self.assertEqual(res.settlement_payout, 0.0)

    def test_insurance_fast_track_settlement_math(self):
        spec = DomainRegistry.get("insurance")
        payload = {
            "incident_type": "COLLISION", "claimed_loss": 2500.0, "policy_deductible": 500.0,
            "driver_fault_ratio": 0.0, "has_police_report": True, "prior_claims_count": 1
        }
        res, _ = self.engine.evaluate_symbolic_rules(payload, spec)
        self.assertEqual(res.decision, "AUTO_APPROVED_PAYOUT")
        self.assertEqual(res.settlement_payout, 2000.0)

    # 4. Finance Domain Unit Tests
    def test_finance_subprime_rejection(self):
        spec = DomainRegistry.get("finance")
        payload = {
            "annual_income": 100000.0, "monthly_debt": 1000.0, "credit_score": 579,
            "requested_loan_amount": 200000.0, "property_value": 300000.0, "employment_years": 5.0,
            "is_first_time_buyer": False
        }
        res, _ = self.engine.evaluate_symbolic_rules(payload, spec)
        self.assertEqual(res.decision, "REJECTED")

    def test_finance_prime_rate_approval(self):
        spec = DomainRegistry.get("finance")
        payload = {
            "annual_income": 150000.0, "monthly_debt": 1500.0, "credit_score": 790,
            "requested_loan_amount": 300000.0, "property_value": 400000.0, "employment_years": 4.0,
            "is_first_time_buyer": False
        }
        res, _ = self.engine.evaluate_symbolic_rules(payload, spec)
        self.assertEqual(res.decision, "AUTO_APPROVED")
        self.assertEqual(res.approved_interest_rate, 5.85)

    def test_finance_short_employment_review(self):
        spec = DomainRegistry.get("finance")
        payload = {
            "annual_income": 110000.0, "monthly_debt": 900.0, "credit_score": 720,
            "requested_loan_amount": 250000.0, "property_value": 300000.0, "employment_years": 1.5,
            "is_first_time_buyer": True
        }
        res, _ = self.engine.evaluate_symbolic_rules(payload, spec)
        self.assertEqual(res.decision, "MANUAL_UNDERWRITING")
        self.assertEqual(res.approved_interest_rate, 7.25)

    # 5. E-Commerce Domain Unit Tests
    def test_ecommerce_clearance_coupon_exclusion(self):
        spec = DomainRegistry.get("ecommerce")
        payload = {
            "cart_total": 200.0, "items_count": 3, "customer_tier": "GOLD",
            "coupon_code": "SAVE20", "contains_clearance_items": True
        }
        res, _ = self.engine.evaluate_symbolic_rules(payload, spec)
        self.assertEqual(res.decision, "PROMO_EXCLUDED")
        self.assertEqual(res.discount_percentage, 0.0)
        self.assertEqual(res.final_price, 200.0)

    def test_ecommerce_platinum_discount_math(self):
        spec = DomainRegistry.get("ecommerce")
        payload = {
            "cart_total": 400.0, "items_count": 2, "customer_tier": "PLATINUM",
            "coupon_code": "NONE", "contains_clearance_items": False
        }
        res, _ = self.engine.evaluate_symbolic_rules(payload, spec)
        self.assertEqual(res.decision, "DISCOUNT_APPLIED")
        self.assertEqual(res.discount_percentage, 25.0)
        self.assertEqual(res.final_price, 300.0)
        self.assertTrue(res.free_shipping)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--unittest":
        unittest.main(argv=[sys.argv[0]])
    else:
        success = run_multi_domain_suite()
        sys.exit(0 if success else 1)
