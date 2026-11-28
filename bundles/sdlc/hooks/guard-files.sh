#!/usr/bin/env bash
# PreToolUse guard for file edits: secret and credential files are edited by people, not Claude.
HOOK_INPUT="$(cat)"
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

path="$(json_get .tool_input.file_path)"
[ -z "$path" ] && path="$(json_get .tool_input.notebook_path)"
[ -z "$path" ] && exit 0

name="$(basename "$path")"

case "$name" in
  .env.example|.env.sample|.env.template) exit 0 ;;
  .env|.env.*|*.pem|*.key|*.p12|*.pfx|*.jks|*.keystore|id_rsa*|id_ed25519*|credentials.json|service-account*.json|.npmrc|.pypirc)
    block "'$name' may hold secrets. Ask the user to edit it; add placeholders to .env.example instead." ;;
esac

exit 0
