"""Proves every step of REAL3 on this machine, in a fresh playground, and saves the real output for the slides.

    python demos/agents/check.py          (scripts/test-agents.ps1 and .sh run this)

Writes results/real3-run.md: the transcripts the deck shows (paths shortened, colors removed).
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1]
PLAY = LAB / "playground"
SHOP = PLAY / "shop"
PY = sys.executable
ANSI = re.compile(r"\x1b\[[0-9;]*m")
fails = 0
log = []  # (title, command, output) for results/real3-run.md


def clean(text):
    text = ANSI.sub("", text)
    for p in (str(LAB) + "\\", str(LAB).replace("\\", "/") + "/"):
        text = text.replace(p, "")
    return text.rstrip()


def run(*cmd, cwd=SHOP, title=None):
    p = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)  # in screen order
    out = clean(p.stdout)
    if title:
        shown = " ".join(c if c != PY else "python" for c in cmd).replace(str(PLAY / "agent.py"), "..\\agent.py")
        log.append((title, shown, out))
    return p.returncode, out


def check(name, ok, detail=""):
    global fails
    if ok:
        print(f"  \033[32mPASS\033[0m  {name}")
    else:
        fails += 1
        print(f"  \033[31mFAIL\033[0m  {name}\n{detail}")


def agents_at_once(a, b, extra=()):
    """Agent A starts; as soon as it has READ pricing.py, agent B starts. B thinks longer, so it writes last
    (like a viewer starting B in a second terminal a moment later). Returns both outputs."""
    pa = subprocess.Popen([PY, str(PLAY / "agent.py"), "discount", "--think", "4", *extra], cwd=a,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    first = []
    for line in pa.stdout:
        first.append(line)
        if "read pricing.py" in line:
            break
    pb = subprocess.Popen([PY, str(PLAY / "agent.py"), "tax", "--think", "10", *extra], cwd=b,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return clean("".join(first) + pa.communicate()[0]), clean(pb.communicate()[0])


def main():
    if shutil.which("git") is None:
        sys.exit("git is not installed (or not on PATH).")
    code, out = run(PY, str(HERE / "playground.py"), cwd=LAB)
    if code:
        sys.exit(out)

    print("\n[1/3] two agents, ONE folder")
    out_a, out_b = agents_at_once(SHOP, SHOP)
    log.append(("Two agents in one folder: agent A", "python ..\\agent.py discount", out_a))
    log.append(("Two agents in one folder: agent B (started a moment later)", "python ..\\agent.py tax", out_b))
    pricing = (SHOP / "pricing.py").read_text()
    check("agent A finished with green tests", "tests: 3 tests OK" in out_a and "done" in out_a, out_a)
    check("agent B wrote last: the tax is there, A's discount is gone (lost update)",
          "8% sales tax, rounded" in pricing and "TODO agent A" in pricing, pricing)
    code, out = run(PY, "-m", "unittest", title="Then the tests")
    check("A's own test now fails (test_discount)", code != 0 and "test_discount" in out, out)
    run("git", "diff", "--stat", title="What changed in the shared folder")

    print("\n[2/3] worktrees: one folder per agent")
    run(PY, str(HERE / "playground.py"), cwd=LAB)
    run("git", "worktree", "add", "../shop-a", "-b", "agent/discount", title="A worktree without the hook")
    code, out = run(PY, "app.py", cwd=PLAY / "shop-a", title="Run the shop in the new worktree")
    check("a new worktree has no .env: the shop can't run", code != 0 and "no .env" in out, out)
    run("git", "worktree", "remove", "../shop-a")
    shutil.copy2(PLAY / "hooks" / "post-checkout", SHOP / ".git" / "hooks" / "post-checkout")
    code, out = run("git", "worktree", "add", "../shop-a", "agent/discount", title="Same worktree, hook installed")
    code_b, out_b = run("git", "worktree", "add", "../shop-b", "-b", "agent/tax")
    check("post-checkout copied .env into each new worktree",
          out.count("copied .env") == 1 and out_b.count("copied .env") == 1, out + out_b)
    code, out = run(PY, "app.py", cwd=PLAY / "shop-a")
    check("the shop runs in the new worktree", code == 0 and "Nexoma Demo Shop" in out, out)
    run("git", "worktree", "list", title="git worktree list")
    code, out = run("git", "worktree", "add", "../shop-x", "main", title="The same branch twice?")
    check("git refuses the same branch in two worktrees", code != 0 and "is already used by worktree" in out, out)

    out_a, out_b = agents_at_once(PLAY / "shop-a", PLAY / "shop-b", ["--commit"])
    log.append(("Worktrees: agent A in shop-a", "python ..\\agent.py discount --commit", out_a))
    log.append(("Worktrees: agent B in shop-b", "python ..\\agent.py tax --commit", out_b))
    check("both agents finish green and commit on their own branch",
          "committed" in out_a and "committed" in out_b and "OK" in out_a and "OK" in out_b, out_a + out_b)
    code, out = run("git", "merge", "agent/discount", "agent/tax", title="Merge both branches")
    check("both branches merge cleanly", code == 0, out)
    run("git", "log", "--oneline", "--graph", title="History")
    code, out = run(PY, "-m", "unittest")
    check("all 5 tests pass on main", code == 0 and "Ran 5 tests" in out, out)
    code, out = run(PY, "app.py", title="The shop on main: both changes")
    check("total with discount + tax = 155.50", out.rstrip().endswith("155.50"), out)

    run("git", "worktree", "remove", "../shop-a", title="Clean up: remove")
    shutil.rmtree(PLAY / "shop-b")
    code, out = run("git", "worktree", "list", title="Folder deleted by hand: git still remembers it")
    check("a worktree folder deleted by hand shows as prunable", "prunable" in out, out)
    run("git", "worktree", "prune", "-v", title="git worktree prune")
    code, out = run("git", "worktree", "list")
    check("git worktree prune forgets it", "shop-b" not in out, out)
    run("git", "branch", "-d", "agent/discount", "agent/tax")

    print("\n[3/3] stacked PRs: one big agent change -> 3 small layers")
    run("git", "worktree", "add", "../shop-c", "-b", "coupons/1-rules")
    C = PLAY / "shop-c"
    code, out = run(PY, str(PLAY / "agent.py"), "coupons", "--think", "1", cwd=C, title="Agent C: one big change")
    check("agent C writes 7 files and its tests pass", code == 0 and "in 7 files" in out and "OK" in out, out)
    run("git", "add", "-A", cwd=C)
    code, big = run("git", "diff", "--cached", "--stat", cwd=C, title="The one big PR")
    run("git", "reset", "-q", cwd=C)
    layers = [("coupons/1-rules", ["coupons.py", "test_coupons.py"], "Coupons 1/3: the rules"),
              ("coupons/2-checkout", ["checkout.py", "test_checkout.py"], "Coupons 2/3: checkout"),
              ("coupons/3-receipt", ["-A"], "Coupons 3/3: receipt + app --coupon")]
    for n, (branch, files, msg) in enumerate(layers):
        if n:
            run("git", "switch", "-c", branch, cwd=C)
        run("git", "add", *files, cwd=C)
        run("git", "commit", "-q", "-m", msg, cwd=C)
    run("git", "log", "--oneline", "--graph", "main..", cwd=C, title="The stack")
    sizes = []
    for n, (branch, _, _) in enumerate(layers):
        base = "main" if n == 0 else layers[n - 1][0]
        _, stat = run("git", "diff", "--shortstat", base, branch, cwd=C, title=f"Layer {n + 1}: git diff --shortstat {base} {branch}")
        sizes.append(sum(int(x) for x in re.findall(r"(\d+) (?:insertion|deletion)", stat)))
    total = sum(int(x) for x in re.findall(r"(\d+) (?:insertion|deletion)", big))
    check(f"one {total}-line change became 3 layers of {' / '.join(map(str, sizes))} lines", len(sizes) == 3 and sum(sizes) == total
          and max(sizes) < total / 2, big)
    check("each layer passes its own tests (what CI runs per PR)", all(layer_ok(b) for b, _, _ in layers))

    run("git", "switch", "coupons/1-rules", cwd=C)
    code, out = run(PY, str(PLAY / "agent.py"), "review-fix", "--think", "1", "--commit", cwd=C, title="Review fix on layer 1")
    check("review fix committed on the bottom layer", code == 0 and "committed" in out, out)
    run("git", "switch", "coupons/3-receipt", cwd=C)
    code, out = run("git", "rebase", "--update-refs", "coupons/1-rules", cwd=C, title="Restack: rebase the top, update every branch")
    check("git rebase --update-refs moved layer 2 too", code == 0 and "refs/heads/coupons/2-checkout" in out, out)
    run("git", "log", "--oneline", "--graph", "main..", cwd=C, title="The stack after the fix")
    check("after the restack every layer still passes", all(layer_ok(b) for b, _, _ in layers))
    code, out = run(PY, "app.py", "--coupon", "WINTER25", cwd=C, title="The finished feature")
    check("app --coupon WINTER25 prints TOTAL 129.58", out.rstrip().endswith("129.58"), out)

    write_results()
    print()
    if fails == 0:
        print("\033[32mALL CHECKS PASSED\033[0m")
        return 0
    print(f"\033[31m{fails} CHECK(S) FAILED\033[0m")
    return 1


def layer_ok(branch):
    """Test one layer alone, in a throwaway detached worktree: like CI does for each PR of a stack."""
    tmp = PLAY / "ci-check"
    run("git", "worktree", "add", "--detach", str(tmp), branch)
    code, _ = run(PY, "-m", "unittest", cwd=tmp)
    run("git", "worktree", "remove", "--force", str(tmp))
    return code == 0


def write_results():
    out = ["# REAL3: real output of demos/agents/check.py", "",
           f"git {subprocess.run(['git', '--version'], capture_output=True, text=True).stdout.split()[2]} · "
           f"Python {sys.version.split()[0]} · deterministic agents (no AI): same output every run except commit hashes", ""]
    for title, cmd, text in log:
        out += [f"## {title}", "", "```text", f"> {cmd}", text, "```", ""]
    (LAB / "results" / "real3-run.md").write_text("\n".join(out), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    sys.exit(main())
