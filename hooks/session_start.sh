#!/bin/sh
# SessionStart: two warnings, silent otherwise. Anything printed here is added to the
# session's context, so keep it short.
#
# 1. Uncommitted instruction files are already in force: agents load them from disk, so an
#    edit nobody reviewed is steering this session (LESSONS.md L-010).
# 2. The project was set up from an older version of this kit.

root=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
cd "$root" || exit 0

changed=$(git status --porcelain -- CLAUDE.md AGENTS.md AGENTS.override.md .protected-paths \
  .claude .codex .githooks scripts/merge-pr.sh 2>/dev/null | grep -v '\.claude/settings\.local\.json$' \
  | grep -v '\.claude/worktrees/')
if [ -n "$changed" ]; then
  echo "project-workflow: these agent instruction or guard files have uncommitted changes, and"
  echo "they are already in force for this session. Tell the user before doing anything else,"
  echo "and ask whether they meant them:"
  printf '%s\n' "$changed" | sed 's/^/  /'
fi

kit_version=$(sed -n 's/.*"version": *"\([^"]*\)".*/\1/p' "${CLAUDE_PLUGIN_ROOT:-.}/.claude-plugin/plugin.json" 2>/dev/null | head -1)
project_version=$(sed -n 's/.*project-workflow v\([0-9]*\.[0-9]*\.[0-9]*\).*/\1/p' AGENTS.md 2>/dev/null | head -1)
if [ -n "$kit_version" ] && [ -n "$project_version" ] && [ "$kit_version" != "$project_version" ]; then
  echo "project-workflow: this repo follows kit v$project_version; the installed kit is v$kit_version."
  echo "Mention once that \"sync the workflow\" would show what changed. Don't sync unasked."
fi
exit 0
