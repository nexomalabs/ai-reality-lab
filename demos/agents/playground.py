"""Make a fresh playground for the worktrees + stacked PRs demo (REAL3).

    python demos/agents/playground.py                 the starter shop: main branch, one commit, a .env
    python demos/agents/playground.py --hook          ... and the post-checkout hook already installed
    python demos/agents/playground.py --start stack   ... and discount + tax already on main (start of the stacked PRs part)

Creates (git-ignored by this repo, safe to delete):

    playground/
      shop/          a small git repo: app.py, pricing.py, tests, .gitignore, .worktreeinclude, .env (not tracked)
      hooks/         post-checkout, ready to copy into shop/.git/hooks
      agent.py       launcher: run `python ..\\agent.py discount` from inside any worktree
"""
import argparse
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[1]
PLAY = LAB / "playground"
SHOP = PLAY / "shop"
MARKER = PLAY / ".nexoma-playground"  # only a folder with this file is ever deleted

GITIGNORE = "# secrets and local files: never committed\n.env\n__pycache__/\n"
WORKTREEINCLUDE = "# git-ignored files a new worktree needs (read by our post-checkout hook, Claude Code and Codex)\n.env\n"
ENV = "STORE_NAME=Nexoma Demo Shop\nCURRENCY=USD\nPAYMENT_API_KEY=demo-key-not-real\n"
LAUNCHER = f'''"""Runs the demo agent from the lab, so `python ..\\\\agent.py discount` works in every worktree."""
import runpy
import sys

sys.argv[0] = r"{HERE / "agent.py"}"
runpy.run_path(sys.argv[0], run_name="__main__")
'''


def git(*args, cwd=SHOP):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def remove(path):
    def unlock(fn, p, _):  # git marks its object files read-only: Windows refuses to delete them
        os.chmod(p, stat.S_IWRITE)
        fn(p)
    shutil.rmtree(path, onexc=unlock) if sys.version_info >= (3, 12) else shutil.rmtree(path, onerror=unlock)


def main():
    ap = argparse.ArgumentParser(description="Make a fresh playground for REAL3.")
    ap.add_argument("--hook", action="store_true", help="install the post-checkout hook too")
    ap.add_argument("--start", choices=["worktrees", "stack"], default="worktrees",
                    help="stack = discount + tax already merged on main")
    args = ap.parse_args()

    for key in ("user.name", "user.email"):
        if subprocess.run(["git", "config", key], capture_output=True).returncode:
            sys.exit(f'Git needs your name for commits first:  git config --global {key} "..."')

    if PLAY.exists():
        if not MARKER.exists():
            sys.exit(f"{PLAY} exists but wasn't made by this script. Move it away first.")
        try:
            remove(PLAY)
        except PermissionError:  # Windows: a terminal or editor still has a folder in there open
            sys.exit("Can't delete the old playground: a terminal or editor is still inside it.\n"
                     "cd back to the ai-reality-lab folder in every terminal (and close playground files), then run this again.")
    SHOP.mkdir(parents=True)
    MARKER.write_text("made by demos/agents/playground.py: safe to delete\n")

    for f in sorted((HERE / "shop").glob("*.py")):
        shutil.copy(f, SHOP / f.name)
    (SHOP / ".gitignore").write_text(GITIGNORE, newline="\n")
    (SHOP / ".worktreeinclude").write_text(WORKTREEINCLUDE, newline="\n")
    git("init", "-q", "-b", "main")
    git("config", "core.autocrlf", "false")  # same bytes on Windows and macOS
    git("add", "-A")
    git("commit", "-q", "-m", "Shop: starter")
    (SHOP / ".env").write_text(ENV, newline="\n")  # after the commit: it's ignored anyway, like a real secret

    (PLAY / "hooks").mkdir()
    shutil.copy2(HERE / "hooks" / "post-checkout", PLAY / "hooks" / "post-checkout")  # copy2 keeps the exec bit
    (PLAY / "agent.py").write_text(LAUNCHER, encoding="utf-8")
    if args.hook or args.start == "stack":
        shutil.copy2(PLAY / "hooks" / "post-checkout", SHOP / ".git" / "hooks" / "post-checkout")

    if args.start == "stack":
        for task in ("discount", "tax"):
            subprocess.run([sys.executable, str(PLAY / "agent.py"), task, "--think", "0"], cwd=SHOP, check=True,
                           capture_output=True)
        git("add", "-A")
        git("commit", "-q", "-m", "10% discount + 8% sales tax")

    print(f"Playground ready: {SHOP}")
    print(f"  branch main, {git('rev-list', '--count', 'HEAD')} commit(s), .env present but not tracked,"
          f" hook {'INSTALLED' if (SHOP / '.git' / 'hooks' / 'post-checkout').exists() else 'not installed yet'}")
    print(f"  next:  cd {SHOP.relative_to(LAB)}")


if __name__ == "__main__":
    main()
