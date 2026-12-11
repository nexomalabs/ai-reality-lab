"""Coupon codes: what a coupon is, and the rules that decide if it can be used.

Layer 1 of the coupons stack. No checkout, no receipt: just the rules.
"""
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Coupon:
    code: str
    kind: str            # "percent" or "fixed"
    value: int           # percent (1-100) or cents
    min_spend: int = 0   # cents, before tax
    expires: date | None = None
    first_order_only: bool = False


CATALOG = {
    "WELCOME10": Coupon("WELCOME10", "percent", 10, first_order_only=True),
    "SAVE5": Coupon("SAVE5", "fixed", 500, min_spend=5000),
    "WINTER25": Coupon("WINTER25", "percent", 25, min_spend=10000, expires=date(2026, 12, 31)),
    "FREEGIFT": Coupon("FREEGIFT", "fixed", 1500, min_spend=12000, expires=date(2026, 6, 30)),
}


class CouponError(ValueError):
    """The coupon exists but can't be used for this order. The message is shown to the customer."""


def find(code):
    coupon = CATALOG.get(code.strip().upper())
    if coupon is None:
        raise CouponError(f"Unknown coupon code: {code}")
    return coupon


def check(coupon, amount, today, first_order=False):
    """Raise CouponError if this coupon can't be used on an order of `amount` cents placed on `today`."""
    if coupon.kind not in ("percent", "fixed"):
        raise CouponError(f"{coupon.code}: unknown coupon type {coupon.kind}")
    if coupon.kind == "percent" and not 1 <= coupon.value <= 100:
        raise CouponError(f"{coupon.code}: a percent coupon must be between 1 and 100")
    if coupon.expires is not None and today >= coupon.expires:
        raise CouponError(f"{coupon.code} expired on {coupon.expires:%b %d, %Y}")
    if amount < coupon.min_spend:
        raise CouponError(f"{coupon.code} needs a subtotal of at least ${coupon.min_spend / 100:,.2f}")
    if coupon.first_order_only and not first_order:
        raise CouponError(f"{coupon.code} is for your first order only")


def amount_off(coupon, amount):
    """Cents taken off by the coupon. Never more than the order itself."""
    if coupon.kind == "percent":
        off = amount * coupon.value // 100
    else:
        off = coupon.value
    return min(off, amount)


def apply(code, amount, today, first_order=False):
    """Find a coupon by code, check it, and return (coupon, cents off)."""
    coupon = find(code)
    check(coupon, amount, today, first_order)
    return coupon, amount_off(coupon, amount)
