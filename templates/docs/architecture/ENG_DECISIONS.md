# {{PROJECT}} Engineering Decisions (ENG)

Engineering implementation patterns, numbered in allocation order and cited from code
comments (`// ENG-004: ...`). Product and architecture decisions are **ADRs** in the Notion
Decision Log ({{DECISION_LOG}}). `ENG-nnn` and `ADR-nnn` are unrelated sequences.

**Rules for this file**

- Entries are **final** once accepted. To change one, amend it in place with an
  `Amended YYYY-MM-DD:` line, or supersede it with a new entry. Never delete; never re-number.
- Rewrite the entry so it is true. Don't append a correction below stale text.
- The entry lands in the same commit as the code that implements it.
- If a decision bans a pattern, name the lint rule that enforces it under **Enforcement**.

---

## Table of Contents

1. [ENG-001: Agent guardrails](#eng-001-agent-guardrails)

---

## ENG-001: Agent guardrails

**Status:** Accepted
**Date:** {{TODAY}}

### Context
Agent instruction files and merge gates decide what every later change is allowed to do.
Instructions are requests the model may follow; a changed rule riding inside a large diff
goes unnoticed, and an uncommitted edit is in force the moment it's on disk.

### Decision
Protected: `CLAUDE.md`, `AGENTS.md` (any depth), `.claude/`, `.codex/`, `.githooks/`,
`scripts/merge-pr.sh`, and paths in `.protected-paths`. Agents propose changes as a diff; a
person approves each one. Destructive commands (force push, `reset --hard`, `rm -rf`, direct
merges, skipping hooks) need a person's go-ahead.

| Layer | Claude Code | Codex |
|---|---|---|
| Written rule | `AGENTS.md` (imported by `CLAUDE.md`) | `AGENTS.md` |
| Per-path | `ask` rules in `.claude/settings.json` | none (no per-file ask) |
| Every edit and shell command | project-workflow plugin hook: asks | `.codex/hooks.json` → `.codex/hooks/guard_protected.py`: refuses |
| Command prefixes | `deny` in `.claude/settings.json` | `.codex/rules/default.rules` |
| Merge | `scripts/merge-pr.sh`: a PR touching protected files needs a person at a terminal | same |

### Rationale
Each layer puts a rule change in front of a person before it's made. The secondary agent
gets the same or stricter limits, never looser.

The hook and the rules are guardrails, not a security boundary. They read command text, so
shell indirection (a variable holding a path, an encoded payload, a script written and then
run) can get past them, and the Codex copy of the hook lives in `.codex/`, which an agent
that got past it could edit. They stop the ordinary mistake. The boundaries are the agent's
sandbox and a person reading the protected-file diff before `scripts/merge-pr.sh` merges it.

CI follows the same idea: workflows get a read-only `GITHUB_TOKEN` (`permissions:
contents: read`) and pin every action to a full commit SHA, kept current by Dependabot.

### Consequences
Updating a rule takes an explicit approval in conversation. Rule changes made any other way
still show in the PR diff.

### Enforcement
The hooks and permission rules above. The guard fails closed and is tested in the
project-workflow kit (`tests/test_guard.py`).

### Rejected alternatives
- Instructions alone: the model chooses whether to follow them.
- A typed confirmation in the merge script: adds friction on every merge for a risk the
  hooks already cover.

---

<!-- Entry template — copy for each new decision:

## ENG-NNN: Title

**Status:** Accepted | Amended | Superseded by ENG-MMM
**Date:** YYYY-MM-DD
**Related:** ADR-nnn, #issue

### Context
What forced the decision. The constraint or incident, concretely.

### Decision
The rule, stated so code can be checked against it. Tables and tests over prose.

### Rationale
Why this over the alternatives.

### Consequences
What it costs, what it makes impossible, what code must now do.

### Enforcement
Lint rule / test / server check that holds the line, or "convention only".

### Rejected alternatives
Each with the one-line reason it lost.

-->
