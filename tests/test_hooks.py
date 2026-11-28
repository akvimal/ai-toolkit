#!/usr/bin/env python3
"""Behaviour tests for the guard hooks (Claude plugin hooks + provider-agnostic git hooks).
Needs bash and git. Run directly or via scripts/validate.py."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLAUDE_HOOKS = ROOT / "bundles/sdlc/hooks"
GIT_HOOKS = ROOT / "git-hooks"
BASH = shutil.which("bash")
results = []


def check(label, got, want):
    ok = got == want
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} {label} (exit {got}, want {want})")


def git(repo, *args, env=None, input=None):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=env, input=input)


def new_repo(tmp: Path, hooks=False):
    repo = tmp / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.email", "t@example.com")
    git(repo, "config", "user.name", "t")
    if hooks:
        dest = repo / ".githooks"
        shutil.copytree(GIT_HOOKS, dest, ignore=shutil.ignore_patterns("*.md"))
        for f in dest.iterdir():
            f.chmod(0o755)
        git(repo, "config", "core.hooksPath", ".githooks")
    return repo


def claude_hook(script, payload):
    r = subprocess.run([BASH, str(CLAUDE_HOOKS / script)], input=json.dumps(payload), capture_output=True, text=True)
    return r.returncode


def test_claude_hooks(tmp):
    repo = new_repo(tmp)
    git(repo, "commit", "-q", "--allow-empty", "-m", "chore: init")
    cmd = lambda c: {"cwd": str(repo), "tool_input": {"command": c}}  # noqa: E731
    check("claude: commit on main blocked", claude_hook("guard-bash.sh", cmd("git commit -m x")), 2)
    check("claude: push on main blocked", claude_hook("guard-bash.sh", cmd("git push")), 2)
    check("claude: git status allowed", claude_hook("guard-bash.sh", cmd("git status")), 0)
    git(repo, "switch", "-q", "-c", "feat/1-x")
    check("claude: commit on branch allowed", claude_hook("guard-bash.sh", cmd('git commit -m "feat: x (#1)"')), 0)
    check("claude: push branch allowed", claude_hook("guard-bash.sh", cmd("git push -u origin HEAD")), 0)
    check("claude: push HEAD:main blocked", claude_hook("guard-bash.sh", cmd("git push origin HEAD:main")), 2)
    check("claude: --no-verify blocked", claude_hook("guard-bash.sh", cmd("git commit --no-verify -m x")), 2)
    check("claude: branch named *main* allowed", claude_hook("guard-bash.sh", cmd("git push origin feat/1-main-menu")), 0)
    # Only the push's own arguments decide whether it targets main (issue #5).
    for label, command, want in (
        ("push then PR with --base main allowed", "git push -u origin HEAD && gh pr create --base main", 0),
        ("main on another line allowed", "git push -u origin HEAD\ngh pr create --base main", 0),
        ("main before the push allowed", "git log main..HEAD; git push -u origin HEAD", 0),
        ("main after a pipe allowed", "git push -u origin HEAD 2>&1 | grep main ", 0),
        ("chained push to main blocked", "git status && git push origin main", 2),
        ("push to main then more blocked", "git push origin main && echo done", 2),
        ("push to main with ; blocked", "git push origin main; echo done", 2),
        ("redirect before main blocked", "git push 2>&1 origin main", 2),
        ("continued line to main blocked", "git push origin \\\n  main", 2),
    ):
        check(f"claude: {label}", claude_hook("guard-bash.sh", cmd(command)), want)
    # Quoted and fully qualified refs name the same branch (issue #7).
    for command, want in (
        ('git push origin "main"', 2),
        ("git push origin 'master'", 2),
        ("git push origin refs/heads/main", 2),
        ("git push origin HEAD:refs/heads/master", 2),
        ('git push origin "HEAD:main"', 2),
        ('git push origin +"refs/heads/main"', 2),
        ('git push origin "feat/main"', 0),
        ("git push origin refs/heads/feat/main", 0),
        ('git push origin "feat/1-main-menu"', 0),
        # Quoted text that merely ends in the branch name is not a ref (issue #9).
        ('git commit -m "docs: never git push origin main"', 0),
        ("git commit -m 'fix: block git push to \"main\"'", 0),
        ('gh pr create --title "guard git push to main"', 0),
        ('gh issue comment 7 --body "Blocked: git push origin refs/heads/main"', 0),
        ('git push -o "merge_request.description=sync with main" origin feat/1-x', 0),
        ('git push -u origin HEAD -o "merge_request.title=Merge into master"', 0),
        ('git push -o "ci.variable=A B" origin "main"', 2),
        ('git push origin HEAD:"main"', 2),
    ):
        check(f"claude: {command} -> {want}", claude_hook("guard-bash.sh", cmd(command)), want)
    f = lambda p: {"tool_input": {"file_path": p}}  # noqa: E731
    check("claude: edit .env blocked", claude_hook("guard-files.sh", f("/r/.env")), 2)
    check("claude: edit .env.local blocked", claude_hook("guard-files.sh", f("/r/.env.local")), 2)
    check("claude: edit .env.example allowed", claude_hook("guard-files.sh", f("/r/.env.example")), 0)
    check("claude: edit key.pem blocked", claude_hook("guard-files.sh", f("/r/certs/key.pem")), 2)
    check("claude: edit app.ts allowed", claude_hook("guard-files.sh", f("/r/src/app.ts")), 0)


def test_git_hooks(tmp):
    repo = new_repo(tmp, hooks=True)
    (repo / "a.txt").write_text("a")
    git(repo, "add", "a.txt")
    check("git: first commit on new repo allowed", git(repo, "commit", "-q", "-m", "chore: init").returncode, 0)
    (repo / "b.txt").write_text("b")
    git(repo, "add", "b.txt")
    check("git: commit on main blocked", git(repo, "commit", "-q", "-m", "feat: b").returncode, 1)
    env = {**os.environ, "ALLOW_MAIN_COMMIT": "1"}
    check("git: ALLOW_MAIN_COMMIT override", git(repo, "commit", "-q", "-m", "chore: b", env=env).returncode, 0)
    git(repo, "switch", "-q", "-c", "feat/2-c")
    (repo / "c.txt").write_text("c")
    git(repo, "add", "c.txt")
    check("git: non-conventional message blocked", git(repo, "commit", "-q", "-m", "added stuff").returncode, 1)
    check("git: conventional message allowed", git(repo, "commit", "-q", "-m", "feat(c): add c (#2)").returncode, 0)
    (repo / ".env").write_text("SECRET=1")
    git(repo, "add", "-f", ".env")
    check("git: staged .env blocked", git(repo, "commit", "-q", "-m", "chore: env").returncode, 1)
    git(repo, "restore", "--staged", ".env")
    (repo / ".env.example").write_text("SECRET=")
    git(repo, "add", ".env.example")
    check("git: .env.example allowed", git(repo, "commit", "-q", "-m", "chore: env example").returncode, 0)

    sha = git(repo, "rev-parse", "HEAD").stdout.strip()
    zero = "0" * 40
    hook = repo / ".githooks/pre-push"
    # Bytes, not text: text mode writes CRLF line endings on Windows, which git never sends.
    run = lambda line: subprocess.run([BASH, str(hook), "origin", "x"], input=line.encode(), capture_output=True).returncode  # noqa: E731
    check("git: push to existing main blocked", run(f"refs/heads/main {sha} refs/heads/main {sha}\n"), 1)
    check("git: create main on new remote allowed", run(f"refs/heads/main {sha} refs/heads/main {zero}\n"), 0)
    check("git: push feature branch allowed", run(f"refs/heads/feat/2-c {sha} refs/heads/feat/2-c {zero}\n"), 0)


if __name__ == "__main__":
    if not BASH or not shutil.which("git"):
        print("SKIP hook tests: bash and git are required")
        sys.exit(0)
    for test in (test_claude_hooks, test_git_hooks):
        with tempfile.TemporaryDirectory() as d:
            test(Path(d))
    failed = results.count(False)
    print(f"hook tests: {len(results) - failed}/{len(results)} passed")
    sys.exit(1 if failed else 0)
