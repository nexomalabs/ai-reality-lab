"""A stand-in for a coding agent: same file habits as a real one, no AI, same result every run.

Like Claude Code or Codex, it READS the files first, THINKS for a while, then WRITES its edits and runs the tests.
If another agent changes a file in the same folder while this one is thinking, this one never notices:
it writes back what it read plus its own change. That's the lost update you see in the video.

Run it from inside the shop repo (or any of its worktrees), through the launcher in playground/:

    python ..\\agent.py discount            agent A: 10% off orders of $100 or more
    python ..\\agent.py tax                 agent B: 8% sales tax
    python ..\\agent.py coupons             agent C: a coupons feature (one big change, 7 files)
    python ..\\agent.py review-fix          the reviewer's fix for coupons.py (layer 1 of the stack)
    add --commit to commit its work, --think 3 to think for 3 seconds (default 8)
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

REPLAY = Path(__file__).resolve().parent / "replay"

TEST_DISCOUNT = '''import unittest

from pricing import discount


class DiscountTest(unittest.TestCase):
    def test_ten_percent_from_100_dollars(self):
        self.assertEqual(discount(20000), 2000)
        self.assertEqual(discount(10000), 1000)

    def test_nothing_under_100_dollars(self):
        self.assertEqual(discount(9999), 0)
'''

TEST_TAX = '''import unittest

from pricing import tax


class TaxTest(unittest.TestCase):
    def test_eight_percent(self):
        self.assertEqual(tax(10000), 800)

    def test_rounds_to_the_nearest_cent(self):
        self.assertEqual(tax(14398), 1152)  # 1151.84 cents
'''

REVIEW_TEST = '''

class LastDayTest(unittest.TestCase):
    def test_coupon_works_on_its_last_day(self):  # review comment: "valid until Dec 31" must work ON Dec 31
        check(CATALOG["WINTER25"], 20000, date(2026, 12, 31))
'''

# name: (who, what it does, {file: [(old, new)]} edits, {file: new content} new files)
TASKS = {
    "discount": ("agent A", "10% off orders of $100 or more",
                 {"pricing.py": [("return 0  # TODO agent A: 10% off orders of $100 or more",
                                  "return amount // 10 if amount >= 10000 else 0  # 10% off orders of $100 or more")]},
                 {"test_discount.py": TEST_DISCOUNT}),
    "tax": ("agent B", "8% sales tax",
            {"pricing.py": [("return 0  # TODO agent B: 8% sales tax",
                             "return (amount * 8 + 50) // 100  # 8% sales tax, rounded to the nearest cent")]},
            {"test_tax.py": TEST_TAX}),
    "coupons": ("agent C", "coupon codes at checkout, with a receipt", {},
                {f.name: f.read_text(encoding="utf-8") for f in sorted((REPLAY / "coupons").glob("*.py"))}),
    "review-fix": ("agent C", "review fix: a coupon must still work on its last day",
                   {"coupons.py": [("today >= coupon.expires", "today > coupon.expires")],
                    "test_coupons.py": [("\n\nif __name__", REVIEW_TEST + "\n\nif __name__")]}, {}),
}

COLORS = {"agent A": "36", "agent B": "35", "agent C": "33"}  # cyan, magenta, yellow


def say(who, text):
    print(f"\033[{COLORS[who]}m[{who}]\033[0m {text}", flush=True)


def run_tests():
    """Run the shop's unit tests. Returns (passed?, one-line summary)."""
    p = subprocess.run([sys.executable, "-m", "unittest"], capture_output=True, text=True)
    out = p.stderr + p.stdout
    ran = next((line for line in out.splitlines() if line.startswith("Ran ")), "Ran ? tests").split(" in ")[0][4:]
    if p.returncode == 0:
        return True, f"{ran} OK"
    failed = sorted({line.split("(")[1].split(")")[0].split(".")[0] for line in out.splitlines()
                     if line.startswith(("FAIL:", "ERROR:")) and "(" in line})
    return False, f"{ran}, FAILED: {', '.join(failed) or 'see python -m unittest'}"


def main():
    ap = argparse.ArgumentParser(description="A stand-in coding agent (no AI, same result every run).")
    ap.add_argument("task", choices=TASKS)
    ap.add_argument("--think", type=float, default=8, help="seconds between reading and writing (default 8)")
    ap.add_argument("--commit", action="store_true", help="commit the work when the tests pass")
    args = ap.parse_args()
    if os.name == "nt":
        os.system("")  # turn on colors in the Windows console
    if not Path("pricing.py").exists():
        sys.exit("Run me from inside the shop repo or one of its worktrees (the folder with pricing.py).")

    who, what, edits, new_files = TASKS[args.task]
    say(who, f"task: {what}")
    say(who, f"working in {Path.cwd()}")

    read = {}  # 1. read: an agent works on the copy it read, not on the live file
    for name in edits:
        read[name] = Path(name).read_text(encoding="utf-8")
        say(who, f"read {name} ({len(read[name].splitlines())} lines)")

    if args.think:  # 2. think
        print(f"\033[{COLORS[who]}m[{who}]\033[0m thinking ", end="", flush=True)
        for _ in range(int(args.think * 2)):
            time.sleep(0.5)
            print(".", end="", flush=True)
        print(flush=True)

    written = 0  # 3. write: what it read + its own change
    for name, changes in edits.items():
        text = read[name]
        for old, new in changes:
            if old not in text:
                sys.exit(f"[{who}] can't find the code to change in {name}. Already done?")
            text = text.replace(old, new)
        Path(name).write_text(text, encoding="utf-8", newline="\n")
        say(who, f"edited {name}")
    for name, text in new_files.items():
        Path(name).write_text(text, encoding="utf-8", newline="\n")
        written += len(text.splitlines())
        say(who, f"wrote {name} (+{len(text.splitlines())} lines)")
    if len(new_files) > 2:
        say(who, f"{written} new lines in {len(new_files)} files")

    ok, summary = run_tests()  # 4. verify
    say(who, f"tests: {summary}")
    if not ok:
        sys.exit(1)
    if args.commit:
        subprocess.run(["git", "add", "-A"], check=True)
        subprocess.run(["git", "commit", "-q", "-m", f"{what[0].upper()}{what[1:]}"], check=True)
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        say(who, f"committed {sha} on {current_branch()}")
    say(who, "done")


def current_branch():
    return subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip() or "(detached)"


if __name__ == "__main__":
    main()
