"""Prices for the demo shop. All money is in cents (whole numbers): no rounding surprises.

Two agents get one TODO each, in this same file, at the same time.
"""


def subtotal(cart):
    return sum(price * qty for _, price, qty in cart)


def total(cart):
    amount = subtotal(cart)
    amount -= discount(amount)
    amount += tax(amount)
    return amount


def discount(amount):
    return 0  # TODO agent A: 10% off orders of $100 or more


def tax(amount):
    return 0  # TODO agent B: 8% sales tax
