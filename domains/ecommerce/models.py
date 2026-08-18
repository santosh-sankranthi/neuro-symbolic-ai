"""
domains/ecommerce/models.py
Data models and schemas for Dynamic E-Commerce Pricing & Coupon Discounts.
"""

from typing import Literal
from pydantic import Field
from core.models import BaseDomainInput, BaseDomainOutput


class CartDiscountPayload(BaseDomainInput):
    """
    Structured shopping cart payload extracted from customer checkout descriptions or chatbot conversations.
    """
    cart_total: float = Field(
        ...,
        ge=0.0,
        description="Gross order subtotal in USD before discounts."
    )
    items_count: int = Field(
        ...,
        ge=1,
        description="Total quantity of distinct or aggregate items in the cart."
    )
    customer_tier: Literal["STANDARD", "SILVER", "GOLD", "PLATINUM"] = Field(
        ...,
        description="Customer loyalty membership tier."
    )
    coupon_code: str = Field(
        default="NONE",
        description="Promotional or discount code entered (e.g. 'SAVE20', 'VIP50', 'NONE')."
    )
    contains_clearance_items: bool = Field(
        default=False,
        description="Whether the cart contains heavily discounted clearance or final-sale items."
    )


class DiscountDecisionResult(BaseDomainOutput):
    """
    Deterministic pricing outcome, calculated discount percentage, and final checkout price.
    """
    decision: Literal["DISCOUNT_APPLIED", "PROMO_EXCLUDED", "STANDARD_PRICING"] = Field(
        ...,
        description="Discount application status."
    )
    discount_percentage: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description="Percentage discount applied to the subtotal (0 - 100%)."
    )
    final_price: float = Field(
        ...,
        ge=0.0,
        description="Net customer checkout price in USD."
    )
    free_shipping: bool = Field(
        ...,
        description="Whether the order qualifies for free standard or expedited shipping."
    )
    audit_reason: str = Field(
        ...,
        description="Promotional policy rationale for applied pricing."
    )
