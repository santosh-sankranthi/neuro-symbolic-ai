"""
domains/insurance/spec.py
Domain specification and test scenarios for Insurance Claims Settlement.
"""

from pathlib import Path
from core.models import DomainSpec
from domains.insurance.models import InsuranceClaimPayload, InsuranceDecisionResult

INSURANCE_RULES_PATH = Path(__file__).parent / "rules.json"

INSURANCE_SCENARIOS = [
    {
        "id": "INS-01",
        "name": "Zero-Fault Collision Fast-Track Settlement",
        "raw_text": (
            "Insured driver was rear-ended at a red light by another vehicle. "
            "Estimated bumper repair loss is $1,800.00. Policyholder has a $500 deductible and 0% fault. "
            "Police accident report #4492 is attached. First claim filed in 3 years."
        ),
        "expected_payload": {
            "incident_type": "COLLISION",
            "claimed_loss": 1800.0,
            "policy_deductible": 500.0,
            "driver_fault_ratio": 0.0,
            "has_police_report": True,
            "prior_claims_count": 0,
        },
        "expected_decision": "AUTO_APPROVED_PAYOUT",
        "expected_reason": "Low-value zero-fault expedited settlement",
    },
    {
        "id": "INS-02",
        "name": "Stolen Vehicle Without Police Report",
        "raw_text": (
            "Reporting stolen catalytic converter valued at $1,200.00 with a $250 deductible. "
            "I have not filed a police report yet as the station was closed."
        ),
        "expected_payload": {
            "incident_type": "THEFT",
            "claimed_loss": 1200.0,
            "policy_deductible": 250.0,
            "driver_fault_ratio": 0.0,
            "has_police_report": False,
            "prior_claims_count": 0,
        },
        "expected_decision": "DENIED",
        "expected_reason": "Theft claim requires mandatory police report",
    },
    {
        "id": "INS-03",
        "name": "Serial Claimant Fraud Flag (4 claims)",
        "raw_text": (
            "Filing comprehensive claim for windshield and hail damage of $2,400.00 ($500 deductible). "
            "Claimant was 0% at fault, police report on file, but customer has filed 4 previous claims in past 2 years."
        ),
        "expected_payload": {
            "incident_type": "COMPREHENSIVE",
            "claimed_loss": 2400.0,
            "policy_deductible": 500.0,
            "driver_fault_ratio": 0.0,
            "has_police_report": True,
            "prior_claims_count": 4,
        },
        "expected_decision": "FRAUD_INVESTIGATION",
        "expected_reason": "High claim frequency triggers special investigation unit",
    },
    {
        "id": "INS-04",
        "name": "Disputed Fault Allocation Disambiguation",
        "raw_text": (
            "Other driver alleged I was 80% at fault in collision, but official police report #8832 explicitly cleared me with 0% fault. "
            "Vehicle bumper damage $2,400.00 with $500.00 deductible. First claim in 3 years."
        ),
        "expected_payload": {
            "incident_type": "COLLISION",
            "claimed_loss": 2400.0,
            "policy_deductible": 500.0,
            "driver_fault_ratio": 0.0,
            "has_police_report": True,
            "prior_claims_count": 0,
        },
        "expected_decision": "AUTO_APPROVED_PAYOUT",
        "expected_reason": "Low-value zero-fault expedited settlement",
    },
    {
        "id": "INS-05",
        "name": "Loss Below Deductible Boundary",
        "raw_text": (
            "Small parking lot scrape on fender estimated at $350.00 repair cost. "
            "Policyholder has a $500.00 deductible and 0% fault. Police report attached, 0 prior claims."
        ),
        "expected_payload": {
            "incident_type": "COLLISION",
            "claimed_loss": 350.0,
            "policy_deductible": 500.0,
            "driver_fault_ratio": 0.0,
            "has_police_report": True,
            "prior_claims_count": 0,
        },
        "expected_decision": "DENIED",
        "expected_reason": "Claimed loss does not exceed policy deductible",
    },
]

INSURANCE_DOMAIN_SPEC = DomainSpec(
    domain_id="insurance",
    name="Auto & Property Insurance Claims Settlement",
    description="Automated adjudication of insurance losses, fault allocations, deductible math, and fraud detection.",
    input_model=InsuranceClaimPayload,
    output_model=InsuranceDecisionResult,
    rules_path=INSURANCE_RULES_PATH,
    extraction_guidelines=[
        "incident_type: Must be one of 'COLLISION', 'COMPREHENSIVE', 'LIABILITY', 'THEFT'.",
        "claimed_loss: Total estimated damage or loss in USD as clean float.",
        "policy_deductible: Deductible amount in USD as clean float.",
        "driver_fault_ratio: Fraction of fault (0.0 to 1.0) attributed to the insured based on verified police determination, not unsupported other-party allegations (e.g. 0% -> 0.0, 50% -> 0.5, 100% -> 1.0).",
        "has_police_report: Boolean True if an official police report was filed/issued/attached; False if unfiled, attempted but unissued, or missing.",
        "prior_claims_count: Integer count of past claims filed in the last 3 years (default 0 if none mentioned).",
    ],
    sample_scenarios=INSURANCE_SCENARIOS,
)
