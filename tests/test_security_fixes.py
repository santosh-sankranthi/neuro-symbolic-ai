"""
tests/test_security_fixes.py
Regression tests for the adversarial audit fixes:

1. Non-finite numbers (NaN/Infinity) rejected before reaching the symbolic engine.
2. Numeric coercion: scientific notation preserved, unicode minus normalized,
   garbage strings rejected instead of synthesized, bool-for-numeric rejected.
3. Non-negativity (ge=0) inferred for numeric fields in non-negative domains.
4. DMN floor rows: negative values can no longer reach approval/payout rows.
5. FEEL expression input fields are decomposed into atomic extractable variables.
"""

import json
import unittest

from core.introspector import introspect_jdm, _is_expression_field, _extract_expression_identifiers
from core.resilience import UniversalSanitizer, UniversalValidator, ResilienceError
from core.symbolic_engine import UniversalSymbolicEngine


EXPENSE_RULES = "domains/expense_rules.json"

BASE = {
    "expense_type": "MEAL",
    "amount": 62.5,
    "has_itemized_receipt": True,
    "is_preapproved": False,
}


def _raw(**over):
    d = dict(BASE)
    d.update(over)
    return json.dumps(d)


class TestNumericCoercionFixes(unittest.TestCase):
    """Coercion must preserve valid numbers and reject garbage."""

    @classmethod
    def setUpClass(cls):
        cls.schema = introspect_jdm(EXPENSE_RULES)
        cls.validator = UniversalValidator(cls.schema)

    def test_scientific_notation_preserved(self):
        data, _ = self.validator.validate_and_sanitize(_raw(amount="1e3"))
        self.assertEqual(data["amount"], 1000.0)
        data, _ = self.validator.validate_and_sanitize(_raw(amount="2.5E2"))
        self.assertEqual(data["amount"], 250.0)

    def test_unicode_minus_normalized(self):
        # U+2212 must map to ASCII '-', not be stripped into a sign flip
        num = UniversalSanitizer._coerce_numeric_string("−50", "amount", float)
        self.assertEqual(num, -50.0)

    def test_currency_and_commas_still_work(self):
        data, _ = self.validator.validate_and_sanitize(_raw(amount="$1,450.00"))
        self.assertEqual(data["amount"], 1450.0)

    def test_k_m_suffixes_still_work(self):
        data, _ = self.validator.validate_and_sanitize(_raw(amount="75k"))
        self.assertEqual(data["amount"], 75000.0)
        data, _ = self.validator.validate_and_sanitize(_raw(amount="1.5M"))
        self.assertEqual(data["amount"], 1500000.0)

    def test_garbage_strings_rejected_not_synthesized(self):
        for garbage in ("12abc34", "75k50", "sixty two", "abc"):
            with self.assertRaises(ResilienceError, msg=f"'{garbage}' must not validate"):
                self.validator.validate_and_sanitize(_raw(amount=garbage))

    def test_bool_for_numeric_rejected(self):
        with self.assertRaises(ResilienceError):
            self.validator.validate_and_sanitize(_raw(amount=True))

    def test_native_numbers_pass_through(self):
        data, _ = self.validator.validate_and_sanitize(_raw(amount=62.5))
        self.assertEqual(data["amount"], 62.5)


class TestNonFiniteRejection(unittest.TestCase):
    """NaN/Infinity must never reach the symbolic engine (it crashes on them)."""

    @classmethod
    def setUpClass(cls):
        cls.validator = UniversalValidator(introspect_jdm(EXPENSE_RULES))

    def test_nan_json_literal_rejected(self):
        raw = '{"expense_type":"MEAL","amount":NaN,"has_itemized_receipt":true,"is_preapproved":false}'
        with self.assertRaises(ResilienceError):
            self.validator.validate_and_sanitize(raw)

    def test_infinity_json_literal_rejected(self):
        raw = '{"expense_type":"MEAL","amount":Infinity,"has_itemized_receipt":true,"is_preapproved":false}'
        with self.assertRaises(ResilienceError):
            self.validator.validate_and_sanitize(raw)

    def test_nan_string_rejected(self):
        with self.assertRaises(ResilienceError):
            self.validator.validate_and_sanitize(_raw(amount="NaN"))

    def test_inf_string_rejected(self):
        with self.assertRaises(ResilienceError):
            self.validator.validate_and_sanitize(_raw(amount="inf"))


class TestNonNegativityInference(unittest.TestCase):
    """Numeric fields in non-negative domains get ge=0 on the dynamic model."""

    @classmethod
    def setUpClass(cls):
        cls.schema = introspect_jdm(EXPENSE_RULES)
        cls.validator = UniversalValidator(cls.schema)

    def test_amount_field_has_ge_zero(self):
        amount_field = next(f for f in self.schema.inputs if f.field_name == "amount")
        self.assertEqual(amount_field.ge, 0.0)

    def test_bool_fields_have_no_ge(self):
        receipt_field = next(f for f in self.schema.inputs if f.field_name == "has_itemized_receipt")
        self.assertIsNone(receipt_field.ge)

    def test_negative_amount_blocked_at_validation(self):
        with self.assertRaises(ResilienceError):
            self.validator.validate_and_sanitize(_raw(amount=-50))


class TestExpressionFieldDecomposition(unittest.TestCase):
    """FEEL computed inputs must expose atomic variables, not the expression text."""

    def test_expression_detection(self):
        self.assertFalse(_is_expression_field("amount"))
        self.assertFalse(_is_expression_field("customer.tier"))
        self.assertTrue(_is_expression_field("(monthly_debt * 12) / annual_income"))

    def test_identifier_extraction(self):
        ids = _extract_expression_identifiers("(monthly_debt * 12) / annual_income")
        self.assertEqual(ids, ["monthly_debt", "annual_income"])
        ids = _extract_expression_identifiers("requested_loan_amount / property_value")
        self.assertEqual(ids, ["requested_loan_amount", "property_value"])

    def test_finance_schema_exposes_atomic_fields(self):
        schema = introspect_jdm("domains/finance/rules.json")
        names = [i.field_name for i in schema.inputs]
        for expected in ("credit_score", "monthly_debt", "annual_income",
                         "requested_loan_amount", "property_value",
                         "employment_years", "is_first_time_buyer"):
            self.assertIn(expected, names)
        # The raw FEEL expression must NOT be an extraction target
        self.assertNotIn("(monthly_debt * 12) / annual_income", names)
        self.assertNotIn("requested_loan_amount / property_value", names)


class TestDMNFloorRows(unittest.TestCase):
    """Direct symbolic evaluation: negatives must not reach approval rows."""

    @classmethod
    def setUpClass(cls):
        cls.engine = UniversalSymbolicEngine()

    def test_expense_negative_amount_rejected(self):
        res, _ = self.engine.evaluate(
            {"expense_type": "MEAL", "amount": -50.0,
             "has_itemized_receipt": True, "is_preapproved": False},
            EXPENSE_RULES,
        )
        self.assertEqual(res["decision"], "REJECTED")
        self.assertEqual(res["reimbursement_ratio"], 0.0)

    def test_loan_negative_dti_declined(self):
        res, _ = self.engine.evaluate(
            {"has_bankruptcy_record": False, "credit_score": 780,
             "debt_to_income_ratio": -10.0, "annual_income": 120000.0},
            "domains/loan_underwriting_rules.json",
        )
        self.assertEqual(res["decision"], "DECLINED")

    def test_loan_negative_income_declined(self):
        res, _ = self.engine.evaluate(
            {"has_bankruptcy_record": False, "credit_score": 780,
             "debt_to_income_ratio": 20.0, "annual_income": -120000.0},
            "domains/loan_underwriting_rules.json",
        )
        self.assertEqual(res["decision"], "DECLINED")

    def test_finance_negative_dti_rejected(self):
        res, _ = self.engine.evaluate(
            {"credit_score": 790, "annual_income": -150000.0, "monthly_debt": 1500.0,
             "requested_loan_amount": 300000.0, "property_value": 400000.0,
             "employment_years": 4.0, "is_first_time_buyer": False},
            "domains/finance/rules.json",
        )
        self.assertEqual(res["decision"], "REJECTED")

    def test_ecommerce_negative_total_no_negative_price(self):
        res, _ = self.engine.evaluate(
            {"cart_total": -500.0, "items_count": 2, "customer_tier": "PLATINUM",
             "coupon_code": "NONE", "contains_clearance_items": False},
            "domains/ecommerce/rules.json",
        )
        self.assertEqual(res["decision"], "STANDARD_PRICING")
        self.assertEqual(res["final_price"], 0.0)

    def test_valid_payloads_unaffected(self):
        res, _ = self.engine.evaluate(
            {"expense_type": "MEAL", "amount": 62.5,
             "has_itemized_receipt": True, "is_preapproved": False},
            EXPENSE_RULES,
        )
        self.assertEqual(res["decision"], "AUTO_APPROVED")


if __name__ == "__main__":
    unittest.main()
