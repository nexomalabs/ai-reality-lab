"""The demo shop: prints the receipt for one cart.

    python app.py
    python app.py --coupon WINTER25

It needs a .env file (store name, currency, a payment key). Like every real secret, .env is git-ignored,
so a brand-new worktree doesn't have it.
"""
import argparse
import sys
from pathlib import Path

from checkout import checkout
from receipt import receipt

CART = [("Keyboard", 7900, 1), ("Mouse", 2550, 2), ("USB-C cable", 999, 3)]  # name, price in cents, quantity


def load_env(folder):
    env = folder / ".env"
    if not env.exists():
        sys.exit(f"ERROR: no .env in {folder}\n"
                 "       This folder can't run the shop: git worktree add only checks out TRACKED files.")
    pairs = (line.split("=", 1) for line in env.read_text().splitlines() if "=" in line and not line.startswith("#"))
    return {k.strip(): v.strip() for k, v in pairs}


def main():
    ap = argparse.ArgumentParser(description="Print the receipt for the demo cart.")
    ap.add_argument("--coupon", help="a coupon code, e.g. WINTER25")
    args = ap.parse_args()
    env = load_env(Path(__file__).resolve().parent)
    print(receipt(CART, checkout(CART, args.coupon), env["STORE_NAME"], env["CURRENCY"]))


if __name__ == "__main__":
    main()
