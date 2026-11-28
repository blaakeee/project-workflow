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
gh pr merge "$pr" --merge
