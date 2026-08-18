"""
tests/test_introspector.py
Unit tests for the JDM schema introspector.
"""

import unittest
from pathlib import Path

from core.introspector import introspect_jdm


class TestJDMIntrospector(unittest.TestCase):

    def test_introspect_expense_rules(self):
        schema = introspect_jdm("domains/expense_rules.json")
        self.assertEqual(schema.model_name, "ExpenseClaim")
        field_names = [i.field_name for i in schema.inputs]
        self.assertIn("has_itemized_receipt", field_names)
        self.assertIn("amount", field_names)
        self.assertIn("expense_type", field_names)
        self.assertIn("is_preapproved", field_names)

        # Verify dynamic Pydantic instantiation
        inst = schema.pydantic_model(
            has_itemized_receipt=True,
            amount=50.0,
            expense_type="MEAL",
            is_preapproved=False
        )
        self.assertEqual(inst.amount, 50.0)

    def test_introspect_loan_rules(self):
        schema = introspect_jdm("domains/loan_underwriting_rules.json")
        self.assertEqual(schema.model_name, "LoanUnderwritingClaim")
        field_names = [i.field_name for i in schema.inputs]
        self.assertIn("credit_score", field_names)
        self.assertIn("annual_income", field_names)
        self.assertIn("debt_to_income_ratio", field_names)
        self.assertIn("has_bankruptcy_record", field_names)

        inst = schema.pydantic_model(
            credit_score=750.0,
            annual_income=120000.0,
            debt_to_income_ratio=25.0,
            has_bankruptcy_record=False
        )
        self.assertEqual(inst.credit_score, 750.0)

    def test_introspect_medical_triage_rules(self):
        schema = introspect_jdm("domains/medical_triage_rules.json")
        self.assertEqual(schema.model_name, "MedicalTriageClaim")
        field_names = [i.field_name for i in schema.inputs]
        self.assertIn("is_conscious", field_names)
        self.assertIn("oxygen_saturation", field_names)
        self.assertIn("heart_rate", field_names)
        self.assertIn("severe_chest_pain", field_names)
        self.assertIn("systolic_bp", field_names)


if __name__ == "__main__":
    unittest.main()
