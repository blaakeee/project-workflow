#!/bin/sh
# Merge a PR only once its CI `verify` check has passed: `scripts/merge-pr.sh <number>`.
#
# When GitHub can't require a check, `gh pr merge` merges a red or still-running PR. This
# waits for verify and merges only if it passed. See docs/guides/BUILD_PROCESS.md § Local gates.
#
# Watches `verify` by name rather than all checks: third-party statuses can sit at
# "pending" indefinitely, so `gh pr checks --watch` never returns.
set -e

pr="$1"
check="${VERIFY_CHECK:-verify}"
if [ -z "$pr" ]; then
  echo "usage: scripts/merge-pr.sh <pr-number>" >&2
  exit 2
fi

tries=0
while :; do
  bucket=$(gh pr checks "$pr" --json name,bucket --jq ".[] | select(.name == \"$check\") | .bucket" 2>/dev/null || true)
  case "$bucket" in
    pass) break ;;
    fail|cancel)
      echo "merge-pr: $check on #$pr is '$bucket'; not merging" >&2
      exit 1 ;;
  esac
  tries=$((tries + 1))
  if [ "$tries" -gt 90 ]; then
    echo "merge-pr: $check on #$pr hasn't finished after 15 minutes; not merging" >&2
    exit 1
  fi
  [ "$tries" = 1 ] && echo "merge-pr: waiting for $check on #$pr..."
  sleep 10
done

echo "merge-pr: $check passed on #$pr"

# The agent guard reads command text, so it can be talked around; this is the check it can't
# be. A PR that changes instruction files or guards merges only when a person, at a terminal,
# has read that part of the diff. Agents' shells have no terminal, so they stop here.
extras=$(grep -v '^[[:space:]]*#' .protected-paths 2>/dev/null | sed 's#^/*##; s#/*$##; /^[[:space:]]*$/d')
is_protected() {
  case "$1" in
    CLAUDE.md|*/CLAUDE.md|AGENTS.md|*/AGENTS.md|AGENTS.override.md|*/AGENTS.override.md) return 0 ;;
    .protected-paths|scripts/merge-pr.sh|.claude/*|.codex/*|.githooks/*) return 0 ;;
  esac
  for e in $extras; do
    case "$1" in "$e"|"$e"/*) return 0 ;; esac
  done
  return 1
}
files=$(gh pr diff "$pr" --name-only) || { echo "merge-pr: couldn't list #$pr's files; not merging" >&2; exit 1; }
protected=""
for f in $files; do
  is_protected "$f" && protected="$protected$f
"
done
if [ -n "$protected" ]; then
  echo "merge-pr: #$pr changes protected files:"
  printf '%s' "$protected" | sed 's/^/  /'
  if [ ! -t 0 ]; then
    echo "merge-pr: a person must review these and run this script in their own terminal" >&2
    exit 1
  fi
  printf 'Review them with: gh pr diff %s -- <file>. Type "merge" to continue: ' "$pr"
  read -r answer
  [ "$answer" = "merge" ] || { echo "merge-pr: not merging" >&2; exit 1; }
fi

gh pr merge "$pr" --merge
