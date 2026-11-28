#!/usr/bin/env bash
# PreToolUse guard for Bash: no commits or pushes on main/master, no skipping git hooks.
# Exit 2 blocks the command and shows the message to Claude. Uses bash regex only (no grep).
HOOK_INPUT="$(cat)"
source "$(dirname "${BASH_SOURCE[0]}")/lib.sh"

cmd="$(json_get .tool_input.command)"
cwd="$(json_get .cwd)"
[ -z "$cmd" ] && exit 0
[ -n "$cwd" ] && cd "$cwd" 2>/dev/null

branch="$(git rev-parse --abbrev-ref HEAD 2>/dev/null)"
on_main=false
case "$branch" in main|master) on_main=true ;; esac

git_prefix='(^|[;&|(`[:space:]])git([[:space:]]+-C[[:space:]]+[^[:space:]]+)?[[:space:]]+'
re_commit="${git_prefix}commit"
re_push="${git_prefix}push"
re_main_ref='[[:space:]:+](main|master)([[:space:]]|$)'
re_no_verify='--no-verify'

is_commit=false; is_push=false
[[ $cmd =~ $re_commit ]] && is_commit=true
[[ $cmd =~ $re_push ]] && is_push=true

if { $is_commit || $is_push; } && [[ $cmd =~ $re_no_verify ]]; then
  block "do not skip git hooks with --no-verify. Fix the failing check instead."
fi

if $on_main && $is_commit; then
  block "you are on '$branch'. Create a branch first: git switch -c <feat|fix|chore>/<issue>-<slug>"
fi

# True if any single push in the command names main/master. Only that push's own
# arguments count, not the rest of the command (e.g. "&& gh pr create --base main").
pushes_to_main() {
  local s="$cmd" part
  s="${s//$'\r'/}"
  s="${s//$'\\\n'/ }"   # join continued lines
  s="${s//>&/>}"        # the & in 2>&1 or &>file does not end a command
  s="${s//&>/>}"
  s="${s//[;&|]/$'\n'}" # one simple command per line
  while IFS= read -r part; do
    [[ $part =~ $re_push ]] || continue
    part="${part//[\"\']/}"          # "main" and main are the same ref
    part="${part//refs\/heads\//}"   # so are refs/heads/main and main
    [[ $part =~ $re_main_ref ]] && return 0
  done <<< "$s"
  return 1
}

if $is_push; then
  if pushes_to_main; then
    block "pushing to main is not allowed. Push your branch and open a PR (/sdlc:ship)."
  fi
  if $on_main; then
    block "you are on '$branch'. Push a feature branch and open a PR (/sdlc:ship)."
  fi
fi

exit 0
