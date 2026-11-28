#!/usr/bin/env python3
"""Fail if an eval run did not really run. Low scores are fine; broken runs are not.

  python scripts/check_eval_results.py <output-dir>/aggregate-result.json

`claude plugin eval --threshold 0` can exit 0 when a case's fixture script failed, so
the CI job checks every run for an error.
"""
import json
import sys
from pathlib import Path


def problems(result: dict) -> list[str]:
    found = []
    if result.get("partial"):
        found.append(f"the run is partial: {result.get('partialReason') or 'no reason given'}")
    if not result.get("cases"):
        found.append("no cases were run")
    for case in result.get("cases", []):
        for arm, runs in case["arms"].items():
            found += [f"{case['name']} [{arm}]: {run['error']}" for run in runs if run.get("error")]
    return found


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"ERROR no results at {path}")
        sys.exit(1)
    errors = problems(json.loads(path.read_text(encoding="utf-8")))
    for e in errors:
        print(f"ERROR {e}")
    print(f"eval results: {len(errors)} problem(s)")
    sys.exit(1 if errors else 0)
