#!/usr/bin/env bash
# Fast checks (the toolkit validator). Used by the Stop hook in .claude/settings.json and by the build step.
# As a Stop hook: exit 2 makes Claude keep working and fix the failure; it runs at most once per stop.
input=""
[ -t 0 ] || input="$(cat)"
case "$input" in *'"stop_hook_active":true'*|*'"stop_hook_active": true'*) exit 0 ;; esac

cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 0

# Nothing changed on this branch → nothing to check.
if [ -z "$(git status --porcelain 2>/dev/null)" ] && \
   [ -z "$(git log --oneline origin/main..HEAD 2>/dev/null | head -1)" ]; then
  exit 0
fi

# "python" first: on Windows "python3" is often the Microsoft Store placeholder.
py=python
command -v "$py" >/dev/null 2>&1 || py=python3

if ! out="$("$py" scripts/validate.py 2>&1)"; then
  echo "Quick check failed (scripts/validate.py). Fix before finishing. Last output:" >&2
  printf '%s\n' "$out" | grep -v '^PASS' | tail -n 40 >&2
  exit 2
fi
exit 0
