# REAL3: real output of demos/agents/check.py

git 2.55.0.windows.3 · Python 3.12.10 · deterministic agents (no AI): same output every run except commit hashes

## Two agents in one folder: agent A

```text
> python ..\agent.py discount
[agent A] task: 10% off orders of $100 or more
[agent A] working in playground\shop
[agent A] read pricing.py (23 lines)
[agent A] thinking ........
[agent A] edited pricing.py
[agent A] wrote test_discount.py (+12 lines)
[agent A] tests: 3 tests OK
[agent A] done
```

## Two agents in one folder: agent B (started a moment later)

```text
> python ..\agent.py tax
[agent B] task: 8% sales tax
[agent B] working in playground\shop
[agent B] read pricing.py (23 lines)
[agent B] thinking ....................
[agent B] edited pricing.py
[agent B] wrote test_tax.py (+11 lines)
[agent B] tests: 5 tests, FAILED: test_discount
```

## Then the tests

```text
> python -m unittest
.F...
======================================================================
FAIL: test_ten_percent_from_100_dollars (test_discount.DiscountTest.test_ten_percent_from_100_dollars)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "playground\shop\test_discount.py", line 8, in test_ten_percent_from_100_dollars
    self.assertEqual(discount(20000), 2000)
AssertionError: 0 != 2000

----------------------------------------------------------------------
Ran 5 tests in 0.001s

FAILED (failures=1)
```

## What changed in the shared folder

```text
> git diff --stat
 pricing.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

## A worktree without the hook

```text
> git worktree add ../shop-a -b agent/discount
Preparing worktree (new branch 'agent/discount')
HEAD is now at 4f05001 Shop: starter
```

## Run the shop in the new worktree

```text
> python app.py
ERROR: no .env in playground\shop-a
       This folder can't run the shop: git worktree add only checks out TRACKED files.
```

## Same worktree, hook installed

```text
> git worktree add ../shop-a agent/discount
Preparing worktree (checking out 'agent/discount')
HEAD is now at 4f05001 Shop: starter
[post-checkout] new worktree: playground/shop-a
[post-checkout]   copied .env
[post-checkout] ready
```

## git worktree list

```text
> git worktree list
playground/shop   4f05001 [main]
playground/shop-a 4f05001 [agent/discount]
playground/shop-b 4f05001 [agent/tax]
```

## The same branch twice?

```text
> git worktree add ../shop-x main
Preparing worktree (checking out 'main')
fatal: 'main' is already used by worktree at 'playground/shop'
```

## Worktrees: agent A in shop-a

```text
> python ..\agent.py discount --commit
[agent A] task: 10% off orders of $100 or more
[agent A] working in playground\shop-a
[agent A] read pricing.py (23 lines)
[agent A] thinking ........
[agent A] edited pricing.py
[agent A] wrote test_discount.py (+12 lines)
[agent A] tests: 3 tests OK
[agent A] committed 6357dee on agent/discount
[agent A] done
```

## Worktrees: agent B in shop-b

```text
> python ..\agent.py tax --commit
[agent B] task: 8% sales tax
[agent B] working in playground\shop-b
[agent B] read pricing.py (23 lines)
[agent B] thinking ....................
[agent B] edited pricing.py
[agent B] wrote test_tax.py (+11 lines)
[agent B] tests: 3 tests OK
[agent B] committed 3ef23a9 on agent/tax
[agent B] done
```

## Merge both branches

```text
> git merge agent/discount agent/tax
Fast-forwarding to: agent/discount
Trying simple merge with agent/tax
Simple merge did not work, trying automatic merge.
Auto-merging pricing.py
Merge made by the 'octopus' strategy.
 pricing.py       |  4 ++--
 test_discount.py | 12 ++++++++++++
 test_tax.py      | 11 +++++++++++
 3 files changed, 25 insertions(+), 2 deletions(-)
 create mode 100644 test_discount.py
 create mode 100644 test_tax.py
```

## History

```text
> git log --oneline --graph
*   377e331 Merge branches 'agent/discount' and 'agent/tax'
|\  
| * 3ef23a9 8% sales tax
* | 6357dee 10% off orders of $100 or more
|/  
* 4f05001 Shop: starter
```

## The shop on main: both changes

```text
> python app.py
Nexoma Demo Shop (USD)
  Keyboard      1 x    79.00
  Mouse         2 x    25.50
  USB-C cable   3 x     9.99
  Subtotal            159.97
  Discount            -15.99
  Tax                 +11.52
  Total               155.50
```

## Clean up: remove

```text
> git worktree remove ../shop-a

```

## Folder deleted by hand: git still remembers it

```text
> git worktree list
playground/shop   377e331 [main]
playground/shop-b 3ef23a9 [agent/tax] prunable
```

## git worktree prune

```text
> git worktree prune -v
Removing worktrees/shop-b: gitdir file points to non-existent location
```

## Agent C: one big change

```text
> python ..\agent.py coupons --think 1
[agent C] task: coupon codes at checkout, with a receipt
[agent C] working in playground\shop-c
[agent C] thinking ..
[agent C] wrote app.py (+37 lines)
[agent C] wrote checkout.py (+48 lines)
[agent C] wrote coupons.py (+65 lines)
[agent C] wrote receipt.py (+29 lines)
[agent C] wrote test_checkout.py (+46 lines)
[agent C] wrote test_coupons.py (+63 lines)
[agent C] wrote test_receipt.py (+31 lines)
[agent C] 319 new lines in 7 files
[agent C] tests: 29 tests OK
[agent C] done
```

## The one big PR

```text
> git diff --cached --stat
 app.py           | 22 +++++++------------
 checkout.py      | 48 +++++++++++++++++++++++++++++++++++++++++
 coupons.py       | 65 ++++++++++++++++++++++++++++++++++++++++++++++++++++++++
 receipt.py       | 29 +++++++++++++++++++++++++
 test_checkout.py | 46 +++++++++++++++++++++++++++++++++++++++
 test_coupons.py  | 63 ++++++++++++++++++++++++++++++++++++++++++++++++++++++
 test_receipt.py  | 31 +++++++++++++++++++++++++++
 7 files changed, 290 insertions(+), 14 deletions(-)
```

## The stack

```text
> git log --oneline --graph main..
* 0727862 Coupons 3/3: receipt + app --coupon
* ad51e74 Coupons 2/3: checkout
* 540f6a0 Coupons 1/3: the rules
```

## Layer 1: git diff --shortstat main coupons/1-rules

```text
> git diff --shortstat main coupons/1-rules
 2 files changed, 128 insertions(+)
```

## Layer 2: git diff --shortstat coupons/1-rules coupons/2-checkout

```text
> git diff --shortstat coupons/1-rules coupons/2-checkout
 2 files changed, 94 insertions(+)
```

## Layer 3: git diff --shortstat coupons/2-checkout coupons/3-receipt

```text
> git diff --shortstat coupons/2-checkout coupons/3-receipt
 3 files changed, 68 insertions(+), 14 deletions(-)
```

## Review fix on layer 1

```text
> python ..\agent.py review-fix --think 1 --commit
[agent C] task: review fix: a coupon must still work on its last day
[agent C] working in playground\shop-c
[agent C] read coupons.py (65 lines)
[agent C] read test_coupons.py (63 lines)
[agent C] thinking ..
[agent C] edited coupons.py
[agent C] edited test_coupons.py
[agent C] tests: 19 tests OK
[agent C] committed 458620a on coupons/1-rules
[agent C] done
```

## Restack: rebase the top, update every branch

```text
> git rebase --update-refs coupons/1-rules
Rebasing (1/3)
Rebasing (2/3)
Rebasing (3/3)
Successfully rebased and updated refs/heads/coupons/3-receipt.
Updated the following refs with --update-refs:
	refs/heads/coupons/2-checkout
```

## The stack after the fix

```text
> git log --oneline --graph main..
* 263c525 Coupons 3/3: receipt + app --coupon
* 84c171f Coupons 2/3: checkout
* 458620a Review fix: a coupon must still work on its last day
* 540f6a0 Coupons 1/3: the rules
```

## The finished feature

```text
> python app.py --coupon WINTER25
Nexoma Demo Shop (USD)
--------------------------------
Keyboard 1 x 79.00         79.00
Mouse 2 x 25.50            51.00
USB-C cable 3 x 9.99       29.97
--------------------------------
Subtotal                  159.97
Coupon WINTER25           -39.99
Tax 8%                     +9.60
TOTAL                     129.58
```
