"""Checkout: the numbers for one order, with an optional coupon.

Layer 2 of the coupons stack. Uses the rules from coupons.py and the prices from pricing.py.
Business rule: a coupon and the automatic 10% discount don't add up. The customer gets the bigger one.
"""
from dataclasses import dataclass
from datetime import date

import coupons
from pricing import discount, subtotal, tax


@dataclass(frozen=True)
class Order:
    subtotal: int
    saving: int          # cents off: the coupon or the automatic discount, whichever is bigger
    saving_label: str    # what the receipt shows next to the saving
    tax: int
    total: int
    coupon: str | None = None
    note: str | None = None  # why a coupon wasn't used, in words the customer understands


def checkout(cart, code=None, today=None, first_order=False):
    if not cart:
        raise ValueError("The cart is empty")
    for name, price, qty in cart:
        if price < 0 or qty < 1:
            raise ValueError(f"Bad cart line: {name} costs {price} cents x {qty}")
    today = today or date.today()
    amount = subtotal(cart)

    auto = discount(amount)
    saving, label, used, note = auto, "Discount 10%" if auto else "Discount", None, None
    if code:
        try:
            coupon, off = coupons.apply(code, amount, today, first_order)
        except coupons.CouponError as e:
            note = str(e)
        else:
            if off > auto:
                saving, label, used = off, f"Coupon {coupon.code}", coupon.code
            else:
                note = f"{coupon.code} saves less than your automatic discount, so we kept the discount"

    after = amount - saving
    vat = tax(after)
    return Order(subtotal=amount, saving=saving, saving_label=label, tax=vat, total=after + vat, coupon=used, note=note)
