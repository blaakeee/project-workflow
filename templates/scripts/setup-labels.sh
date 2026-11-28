#!/bin/sh
# Create the issue label scheme: area:* (where), type:* (what kind), priority (when).
# Usage: scripts/setup-labels.sh area1 area2 ...   (e.g. backend web docs)
# Safe to re-run: --force updates existing labels.
set -e

for a in "$@" docs; do
  gh label create "area:$a" --color 1d76db --force >/dev/null
done
for t in bug gap verify decision; do
  gh label create "type:$t" --color fbca04 --force >/dev/null
done
gh label create p0-launch-blocker --color b60205 --description "Blocks launch" --force >/dev/null
gh label create p1 --color d93f0b --force >/dev/null
gh label create p2 --color 0e8a16 --force >/dev/null
gh label create needs:manual-check --color 5319e7 --description "Merged; a person has not yet watched it work on the real build" --force >/dev/null
echo "labels ready:"; gh label list --limit 100 | cut -f1 | grep -E '^(area:|type:|p[0-2]|needs:)'
