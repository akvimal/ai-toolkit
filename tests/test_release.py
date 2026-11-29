#!/usr/bin/env python3
"""Behaviour tests for promotion, the version check and the installers' decisions.
Uses throwaway git repos; never contacts GitHub. Run directly or via scripts/validate.py."""
import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import check_eval_results  # noqa: E402
import check_versions  # noqa: E402
import install_claude  # noqa: E402
import install_hermes  # noqa: E402
from _common import REPO, bundle_scope  # noqa: E402
from promote import git, out, promote  # noqa: E402

results = []


def check(label, got, want):
    ok = got == want
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'} {label}" + ("" if ok else f" (got {got!r}, want {want!r})"))


def write(repo: Path, path: str, text: str):
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def release_files(repo: Path, version: str, body: str, changelog=True):
    write(repo, "bundles/demo/bundle.yaml", f"name: demo\nversion: {version}\ntargets: [claude]\n")
    write(repo, "bundles/demo/body.md", body)
    write(repo, "CHANGELOG.md", f"## demo {version if changelog else '0.0.0'} - today\n")


def commit(repo: Path, message: str, push=True):
    out(repo, "add", "-A")
    out(repo, "commit", "-q", "-m", message)
    if push:
        out(repo, "push", "-q", "origin", "HEAD")


def run_promote(repo: Path, execute=True, ci_ok=True) -> int:
    with contextlib.redirect_stdout(io.StringIO()):
        return promote(repo, execute, ci=lambda *_: (ci_ok, "success" if ci_ok else "failure"))


def remote(repo: Path, ref: str) -> str:
    return out(repo, "ls-remote", "origin", ref).split("\t")[0]


def test_promote(tmp: Path):
    origin, repo = tmp / "origin.git", tmp / "repo"
    origin.mkdir()
    out(origin, "init", "-q", "--bare", "-b", "main")
    repo.mkdir()
    out(repo, "init", "-q", "-b", "main")
    for key, value in (("user.email", "t@example.com"), ("user.name", "t"), ("core.hooksPath", "no-hooks")):
        out(repo, "config", key, value)
    out(repo, "remote", "add", "origin", str(origin))
    release_files(repo, "1.0.0", "one")
    commit(repo, "chore: one")
    first = out(repo, "rev-parse", "HEAD")

    check("promote: dry run passes", run_promote(repo, execute=False), 0)
    check("promote: dry run pushes nothing", remote(repo, "refs/heads/stable"), "")
    check("promote: failing CI refused", run_promote(repo, ci_ok=False), 1)
    write(repo, "scratch.txt", "x")
    check("promote: dirty tree refused", run_promote(repo), 1)
    (repo / "scratch.txt").unlink()
    out(repo, "switch", "-q", "-c", "feat/x")
    check("promote: other branch refused", run_promote(repo), 1)
    out(repo, "switch", "-q", "main")

    check("promote: first release", run_promote(repo), 0)
    check("promote: stable created", remote(repo, "refs/heads/stable"), first)
    check("promote: version tagged", bool(remote(repo, "refs/tags/demo--v1.0.0")), True)
    check("promote: repeat is a no-op", run_promote(repo), 0)

    release_files(repo, "1.0.0", "two")
    commit(repo, "feat: two")
    check("promote: change without bump refused", run_promote(repo), 1)
    check("versions: change without bump refused", len(check_versions.check(repo, first)), 1)
    release_files(repo, "1.1.0", "two", changelog=False)
    commit(repo, "chore: bump", push=False)
    check("promote: unpushed main refused", run_promote(repo), 1)
    out(repo, "push", "-q", "origin", "HEAD")
    check("promote: missing changelog refused", run_promote(repo), 1)
    check("versions: missing changelog refused", len(check_versions.check(repo, first)), 1)
    check("promote: stable unmoved after refusals", remote(repo, "refs/heads/stable"), first)

    release_files(repo, "1.1.0", "two")
    commit(repo, "docs: changelog")
    check("versions: bumped and logged passes", check_versions.check(repo, first), [])
    check("promote: second release", run_promote(repo), 0)
    check("promote: stable moved", remote(repo, "refs/heads/stable"), out(repo, "rev-parse", "HEAD"))

    released = out(repo, "rev-parse", "HEAD")
    write(repo, "bundles/demo/evals/case/prompt.md", "hello")
    commit(repo, "test: add an eval case")
    check("AC-3 versions: eval-only change needs no bump", check_versions.check(repo, released), [])
    check("AC-3 promote: eval-only change is promotable", run_promote(repo), 0)

    out(repo, "switch", "-q", "-c", "hotfix")
    write(repo, "hotfix.txt", "x")
    commit(repo, "fix: on stable", push=False)
    out(repo, "push", "-q", "origin", "HEAD:stable")
    out(repo, "switch", "-q", "main")
    check("promote: diverged stable refused", run_promote(repo), 1)
    check("promote: git helper reports failure", git(repo, "rev-parse", "--verify", "nope").returncode != 0, True)


def test_installers():
    action = install_claude.marketplace_action
    entry = {"source": "github", "repo": REPO, "ref": "stable"}
    check("claude: not registered -> add", action(None), "add")
    check("claude: stable -> update", action(entry), "update")
    check("claude: unpinned -> conflict", action({"source": "github", "repo": REPO}), "conflict")
    check("claude: local folder -> conflict", action({"source": "directory", "path": "/w"}), "conflict")

    dev, stable = Path("/w/toolkit"), Path("/w/toolkit-stable")
    check("hermes: default checkout is a sibling", install_hermes.default_checkout(dev), stable)
    check("hermes: run from the stable checkout", install_hermes.default_checkout(stable), stable)
    old, new, other = "/w/toolkit/bundles/a/skills", "/w/toolkit-stable/bundles/a/skills", "/else/skills"
    check("hermes: working folder replaced", install_hermes.external_dirs([old, other], [new], dev, stable),
          ([other, new], [old]))
    check("hermes: repeat changes nothing", install_hermes.external_dirs([other, new], [new], dev, stable),
          ([other, new], []))


def test_bundle_scope():
    check("AC-1 scope: default is project", bundle_scope({}), "project")
    check("AC-1 scope: user is kept", bundle_scope({"scope": "user"}), "user")

    scopes = {"helper": "user", "sdlc": "project"}
    plan = install_claude.plan
    check("AC-2 claude: only user bundles by default", plan(scopes, [], None), ([("helper", "user")], []))
    check("AC-2 claude: named project bundle", plan(scopes, ["sdlc"], "/app"),
          ([("helper", "user"), ("sdlc", "project")], []))
    check("AC-2 claude: project bundle needs --project", len(plan(scopes, ["sdlc"], None)[1]), 1)
    check("AC-2 claude: unknown bundle", len(plan(scopes, ["nope"], "/app")[1]), 1)
    check("AC-2 claude: --project needs --bundle", len(plan(scopes, [], "/app")[1]), 1)

    installed = [{"id": "sdlc@vimal-ai", "scope": "user"}, {"id": "helper@vimal-ai", "scope": "user"},
                 {"id": "sdlc@other", "scope": "user"}]
    check("AC-2 claude: user install of a project bundle is reported",
          install_claude.misplaced(scopes, installed, "vimal-ai"), ["sdlc"])

    check("AC-3 hermes: only user bundles by default", install_hermes.select(scopes, []), (["helper"], []))
    check("AC-3 hermes: named bundle added", install_hermes.select(scopes, ["sdlc"]), (["helper", "sdlc"], []))
    check("AC-3 hermes: unknown bundle", len(install_hermes.select(scopes, ["nope"])[1]), 1)


def test_piped_output():
    # The claude CLI prints a check mark, which a piped Windows stream (cp1252) cannot encode.
    code = ("import sys; sys.path.insert(0, 'scripts'); import install_claude as i; "
            "i.run([sys.executable, '-c', 'import sys; sys.stdout.buffer.write(chr(10004).encode())'], True)")
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONDONTWRITEBYTECODE": "1"}
    r = subprocess.run([sys.executable, "-c", code], cwd=Path(__file__).resolve().parent.parent, env=env, capture_output=True)
    check("claude: piped output with a check mark does not crash", r.returncode, 0)


def test_eval_results():
    def result(error=None, **extra):
        run = {"score": 0, "error": error}
        return {"cases": [{"name": "demo", "arms": {"with": [run], "without": [{"score": 1, "error": None}]}}], **extra}

    check("AC-2 evals: clean results pass", check_eval_results.problems(result()), [])
    check("AC-2 evals: a run error is reported", check_eval_results.problems(result("scaffold failed")),
          ["demo [with]: scaffold failed"])
    check("AC-2 evals: a partial run is reported", len(check_eval_results.problems(result(partial=True))), 1)
    check("AC-2 evals: no cases is reported", len(check_eval_results.problems({"cases": []})), 1)


if __name__ == "__main__":
    if not shutil.which("git"):
        print("SKIP release tests: git is required")
        sys.exit(0)
    with tempfile.TemporaryDirectory() as d:
        test_promote(Path(d))
    test_installers()
    test_eval_results()
    test_bundle_scope()
    test_piped_output()
    failed = results.count(False)
    print(f"release tests: {len(results) - failed}/{len(results)} passed")
    sys.exit(1 if failed else 0)
