"""
domains/ecommerce/spec.py
Domain specification and test scenarios for Dynamic E-Commerce Pricing & Coupon Discounts.
"""

from pathlib import Path
from core.models import DomainSpec
from domains.ecommerce.models import CartDiscountPayload, DiscountDecisionResult

ECOMMERCE_RULES_PATH = Path(__file__).parent / "rules.json"

ECOMMERCE_SCENARIOS = [
    {
        "id": "ECOM-01",
        "name": "Platinum VIP Order with Free Shipping",
        "raw_text": (
            "Platinum VIP member checking out 3 designer jackets totaling $340.00 subtotal. "
            "No special coupon entered. Regular non-clearance catalogue items."
        ),
        "expected_payload": {
            "cart_total": 340.0,
            "items_count": 3,
            "customer_tier": "PLATINUM",
            "coupon_code": "NONE",
            "contains_clearance_items": False,
        },
        "expected_decision": "DISCOUNT_APPLIED",
        "expected_reason": "Platinum VIP Tier 25% discount with complimentary expedited shipping",
    },
    {
        "id": "ECOM-02",
        "name": "SAVE20 Coupon Normalization ('save 20')",
        "raw_text": (
            "Standard guest customer purchasing 2 jackets for $160.00 subtotal. "
            "Entered promo coupon 'save 20'. No clearance merchandise."
        ),
        "expected_payload": {
            "cart_total": 160.0,
            "items_count": 2,
            "customer_tier": "STANDARD",
            "coupon_code": "SAVE20",
            "contains_clearance_items": False,
        },
        "expected_decision": "DISCOUNT_APPLIED",
        "expected_reason": "SAVE20 coupon applied with free shipping",
    },
    {
        "id": "ECOM-03",
        "name": "Clearance Coupon Conflict Exclusion",
        "raw_text": (
            "Gold tier customer buying 2 regular shirts for $100 and 1 clearance final-sale bag for $50 ($150 total). "
            "Attempted to apply promotional code SAVE20."
        ),
        "expected_payload": {
            "cart_total": 150.0,
            "items_count": 3,
            "customer_tier": "GOLD",
            "coupon_code": "SAVE20",
            "contains_clearance_items": True,
        },
        "expected_decision": "PROMO_EXCLUDED",
        "expected_reason": "Promotional coupons cannot be combined with clearance items",
    },
    {
        "id": "ECOM-04",
        "name": "Conversational Item Quantity Count",
        "raw_text": (
            "Silver member buying 2 t-shirts, 2 pairs of socks, and 1 cap totaling $85.00. "
            "No coupon code entered, regular items."
        ),
        "expected_payload": {
            "cart_total": 85.0,
            "items_count": 5,
            "customer_tier": "SILVER",
            "coupon_code": "NONE",
            "contains_clearance_items": False,
        },
        "expected_decision": "DISCOUNT_APPLIED",
        "expected_reason": "Silver member 10% discount",
    },
]

ECOMMERCE_DOMAIN_SPEC = DomainSpec(
    domain_id="ecommerce",
    name="Dynamic Pricing & Coupon Discounts",
    description="Automated shopping cart pricing, coupon code validation, VIP loyalty tiers, and shipping qualifications.",
    input_model=CartDiscountPayload,
    output_model=DiscountDecisionResult,
    rules_path=ECOMMERCE_RULES_PATH,
    extraction_guidelines=[
        "cart_total: Subtotal or total cart amount in USD as clean float.",
        "items_count: Total quantity of distinct or aggregate items in the cart as integer (sum multiple items if listed conversationally, e.g. 2 shirts + 2 socks + 1 hat = 5).",
        "customer_tier: Must be one of 'STANDARD', 'SILVER', 'GOLD', 'PLATINUM'.",
        "coupon_code: Upper-case normalized promotional code without spaces (e.g. 'save 20' -> 'SAVE20', 'vip 50' -> 'VIP50', or 'NONE' if omitted).",
        "contains_clearance_items: Boolean True if clearance, final-sale, or outlet items are mentioned; False otherwise.",
    ],
    sample_scenarios=ECOMMERCE_SCENARIOS,
)
