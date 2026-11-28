#!/usr/bin/env bash
# Shared helpers for the sdlc hook scripts.
# Reads one JSON field from $HOOK_INPUT using jq, python3 or node (whichever exists).
json_get() {
  local path="$1"
  if command -v jq >/dev/null 2>&1; then
    printf '%s' "$HOOK_INPUT" | jq -r "$path // empty" 2>/dev/null
  elif command -v python3 >/dev/null 2>&1; then
    printf '%s' "$HOOK_INPUT" | python3 -c '
import json, sys
try:
    d = json.load(sys.stdin)
except Exception:
    d = {}
for k in sys.argv[1].lstrip(".").split("."):
    d = d.get(k) if isinstance(d, dict) else None
print("" if d is None else d)
' "$path" 2>/dev/null
  elif command -v node >/dev/null 2>&1; then
    printf '%s' "$HOOK_INPUT" | node -e '
let s = "";
process.stdin.on("data", c => (s += c)).on("end", () => {
  let d; try { d = JSON.parse(s); } catch { d = {}; }
  for (const k of process.argv[1].replace(/^\./, "").split(".")) d = d == null ? undefined : d[k];
  console.log(d == null ? "" : String(d));
});
' "$path" 2>/dev/null
  fi
}

block() {
  echo "Blocked by sdlc guard: $1" >&2
  exit 2
}
