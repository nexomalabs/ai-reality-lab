"""The demo shop: prints the receipt for one cart.

    python app.py

It needs a .env file (store name, currency, a payment key). Like every real secret, .env is git-ignored,
so a brand-new worktree doesn't have it.
"""
import sys
from pathlib import Path

from pricing import discount, subtotal, tax, total

CART = [("Keyboard", 7900, 1), ("Mouse", 2550, 2), ("USB-C cable", 999, 3)]  # name, price in cents, quantity


def load_env(folder):
    env = folder / ".env"
    if not env.exists():
        sys.exit(f"ERROR: no .env in {folder}\n"
                 "       This folder can't run the shop: git worktree add only checks out TRACKED files.")
    pairs = (line.split("=", 1) for line in env.read_text().splitlines() if "=" in line and not line.startswith("#"))
    return {k.strip(): v.strip() for k, v in pairs}


def money(cents):
    return f"{cents / 100:,.2f}"


def main():
    env = load_env(Path(__file__).resolve().parent)
    print(f"{env['STORE_NAME']} ({env['CURRENCY']})")
    for name, price, qty in CART:
        print(f"  {name:<14}{qty} x {money(price):>8}")
    amount = subtotal(CART)
    off = discount(amount)
    print(f"  {'Subtotal':<18}{money(amount):>8}")
    print(f"  {'Discount':<18}{'-' + money(off):>8}")
    print(f"  {'Tax':<18}{'+' + money(tax(amount - off)):>8}")
    print(f"  {'Total':<18}{money(total(CART)):>8}")


if __name__ == "__main__":
    main()
