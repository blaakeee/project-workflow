# CLAUDE.md

Guidance for Claude Code in this repository.

@AGENTS.md

## {{PROJECT}}

<!-- What it is, who it's for, and the product thesis in 3–5 lines. -->

## Development commands

```bash
{{VERIFY_CMD}}          # The gate: typecheck, build, lint, tests. CI runs the same
scripts/merge-pr.sh <n> # Merge PR <n> only after its CI verify check passes
```

## Stack

| Layer | Tech |
|-------|------|
| | |

## Architecture docs

Before working on a feature, read the relevant doc in `docs/architecture/`:

- **Philosophy first:** `docs/architecture/Philosophy.md`
- **All ENG decisions:** `docs/architecture/ENG_DECISIONS.md`

These contain **final decisions**. Don't re-evaluate them mid-session; flag conflicts with a
`TODO: ARCH QUESTION` comment and ask.
