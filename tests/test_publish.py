#!/usr/bin/env python3
"""Tests for the sdlc publish script (#52 AC-5 to AC-10). Stdlib only; run directly or via validate.py."""
import contextlib
import importlib.util
import io
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.dom import minidom

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "bundles/sdlc/skills/publish/scripts/publish.py"
results = []


def check(label, ok, detail=""):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'} {label}" + (f" ({detail})" if not ok and detail else ""))


def load():
    spec = importlib.util.spec_from_file_location("publish", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


MD = """# Spec - #7 demo

Intro with **bold** text.

## Acceptance criteria
- AC-1 first item
- AC-2 second item

| AC | Test |
|---|---|
| AC-1 | test one |

1. numbered line stays
```
code line stays
```
"""
CSV = "id,test,result\nAC-1,test one,pass\n"


def make_repo(tmp, folder="shared folder", write_cfg=True):
    repo = Path(tmp) / "repo"
    (repo / "docs/specs").mkdir(parents=True)
    (repo / "docs/qa").mkdir(parents=True)
    (repo / "docs/specs/7.md").write_text(MD, encoding="utf-8")
    (repo / "docs/qa/7.md").write_text(MD, encoding="utf-8")
    (repo / "docs/qa/7.csv").write_text(CSV, encoding="utf-8")
    shared = Path(tmp) / folder
    shared.mkdir()
    if write_cfg:
        (repo / ".sdlc.local.yml").write_text(f"shared_folder: {shared.as_posix()}\n", encoding="utf-8")
    return repo, shared


def run(repo, *args):
    r = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(repo), *args],
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def docx_text(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
        for name in z.namelist():
            if name.endswith(".xml") or name.endswith(".rels"):
                minidom.parseString(z.read(name))  # well-formed
    return xml


def test_publish():
    with tempfile.TemporaryDirectory() as tmp:
        repo, shared = make_repo(tmp)
        code, out = run(repo, "7", "docs/specs/7.md", "docs/qa/7.md", "docs/qa/7.csv")
        out_dir = shared / "7"
        names = sorted(p.name for p in out_dir.iterdir()) if out_dir.is_dir() else []
        check("AC-5 md files become docx and csv is copied as is",
              code == 0 and names == ["qa.csv", "qa.docx", "spec.docx"], f"{code} {names} {out}")
        check("AC-5 csv content is identical", (out_dir / "qa.csv").read_text(encoding="utf-8") == CSV)
        (shared / "other.txt").write_text("keep", encoding="utf-8")
        (out_dir / "mine.txt").write_text("keep", encoding="utf-8")
        first = (out_dir / "spec.docx").read_bytes()
        run(repo, "7", "docs/specs/7.md")
        check("AC-5 re-publish is identical and touches nothing else",
              (out_dir / "spec.docx").read_bytes() == first and (shared / "other.txt").exists()
              and (out_dir / "mine.txt").exists() and sorted(p.name for p in out_dir.iterdir()) ==
              sorted(names + ["mine.txt"]))
        xml = docx_text(out_dir / "spec.docx")
        check("AC-6 docx keeps headings, bullets, table and bold",
              'w:val="Heading1"' in xml and 'w:val="Heading2"' in xml and "<w:numPr>" in xml
              and "<w:tbl>" in xml and "<w:b/>" in xml and "test one" in xml)
        check("AC-6 unrecognised text is kept as paragraphs",
              "1. numbered line stays" in xml and "code line stays" in xml)
        check("AC-10 messages show <shared folder>, not the path",
              "<shared folder>/7/" in out and str(shared) not in out and shared.as_posix() not in out, out)


def test_publish_repo_unchanged():
    with tempfile.TemporaryDirectory() as tmp:
        repo, shared = make_repo(tmp)
        snap = {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()}
        run(repo, "7", "docs/specs/7.md")
        after = {p: p.read_bytes() for p in repo.rglob("*") if p.is_file()}
        check("AC-10 repo files are byte-identical after publish", snap == after)


def test_unavailable():
    with tempfile.TemporaryDirectory() as tmp:
        repo, shared = make_repo(tmp, write_cfg=False)
        code, out = run(repo, "7", "docs/specs/7.md")
        check("AC-7 unset folder warns once and exits 0",
              code == 0 and out.count("\n") == 1 and "not set" in out and not any(shared.iterdir()), out)
        (repo / ".sdlc.local.yml").write_text(f"shared_folder: {(Path(tmp) / 'nope').as_posix()}\n", encoding="utf-8")
        code, out = run(repo, "7", "docs/specs/7.md")
        check("AC-7 missing folder warns, exits 0, creates nothing",
              code == 0 and out.count("\n") == 1 and "does not exist" in out and not (Path(tmp) / "nope").exists(), out)
        (repo / ".sdlc.local.yml").write_text(f"shared_folder: {shared.as_posix()}\n", encoding="utf-8")
        (shared / "7").write_text("a file, so the folder cannot be made", encoding="utf-8")
        code, out = run(repo, "7", "docs/specs/7.md")
        check("AC-7 not writable warns, exits 0",
              code == 0 and out.count("\n") == 1 and "not writable" in out, out)


def test_fallback():
    mod = load()
    with tempfile.TemporaryDirectory() as tmp:
        repo, shared = make_repo(tmp)

        def boom(*a):
            raise ValueError("bad")
        mod.to_docx = boom
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            code = mod.main(["--repo", str(repo), "7", "docs/specs/7.md", "docs/qa/7.csv"])
        names = sorted(p.name for p in (shared / "7").iterdir())
        check("AC-8 failed conversion copies the md with a warning, others still publish",
              code == 0 and names == ["qa.csv", "spec.md"] and "warn" in buf.getvalue().lower(), f"{names}")
        check("AC-8 no temp file left and no docx", not any(n.endswith(".tmp") or n.endswith(".docx") for n in names))


def test_robustness():
    with tempfile.TemporaryDirectory() as tmp:
        repo, shared = make_repo(tmp)
        body = "# T\n\nbad \x01 \x1b char\n\n| **H** | a \| b |\n|---|---|\n| x | y |\n\n```\n# not a heading\n```\n"
        (repo / "docs/specs/7.md").write_text(body, encoding="utf-8")
        code, out = run(repo, "7", "docs/specs/7.md")
        check("AC-6 control characters give a well-formed docx", code == 0 and (shared / "7/spec.docx").exists(), out)
        xml = docx_text(shared / "7/spec.docx")
        check("AC-6 fenced # line is not a heading, escaped pipe stays in one cell",
              xml.count('w:val="Heading1"') == 1 and "a | b" in xml and "not a heading" in xml)
        code, out = run(repo, "7", "docs/specs/7.md", "--repo")
        check("AC-9 --repo without a folder is refused, no traceback", code == 2 and "Traceback" not in out, out)


def test_validation():
    with tempfile.TemporaryDirectory() as tmp:
        repo, shared = make_repo(tmp)
        (Path(tmp) / "secret.md").write_text("x", encoding="utf-8")
        (repo / "README.md").write_text("x", encoding="utf-8")
        (repo / "docs/big.md").write_text("a" * (1024 * 1024 + 1), encoding="utf-8")
        (repo / "docs/x.txt").write_text("x", encoding="utf-8")
        (repo / "docs/specs/8.md").write_text("x", encoding="utf-8")
        cases = [("7", "docs/specs/8.md"), ("7", "docs/big.md"), ("7/../x", "docs/specs/7.md"), ("0", "docs/specs/7.md"), ("-1", "docs/specs/7.md"),
                 ("abc", "docs/specs/7.md"), ("../7", "docs/specs/7.md"),
                 ("7", "../secret.md"), ("7", "README.md"), ("7", "docs/../README.md"),
                 ("7", str(Path(tmp) / "secret.md")), ("7", "docs/big.md"), ("7", "docs/x.txt"),
                 ("7", "docs/specs/missing.md")]
        for n, src in cases:
            code, out = run(repo, n, src)
            check(f"AC-9 refuses n={n!r} src={src!r}", code != 0 and not (shared / "7").exists()
                  and not any(shared.iterdir()), f"{code} {out}")


if __name__ == "__main__":
    test_publish()
    test_publish_repo_unchanged()
    test_unavailable()
    test_fallback()
    test_robustness()
    test_validation()
    failed = results.count(False)
    print(f"publish tests: {len(results) - failed}/{len(results)} passed")
    sys.exit(1 if failed else 0)
