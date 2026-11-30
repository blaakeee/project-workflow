# Build Process

## The gate: `{{VERIFY_CMD}}`

One command runs typecheck, build, lint and tests. The same command runs in three places:

| Where | When |
|---|---|
| Locally | Before you push, before any build |
| `.githooks/pre-push` | Every push that touches code (docs-only pushes skip it) |
| `.github/workflows/verify.yml` | Every PR and every push to `{{DEFAULT_BRANCH}}` |

**The gate builds what ships.** A passing type check or dev server proves nothing about the
Docker image or release build; if the deploy artifact can be built in CI, the gate builds it.

A red CI check is the same failure you'd get locally: reproduce with `{{VERIFY_CMD}}`.
Anything worth checking goes **inside** the gate. A check that relies on people remembering
it isn't a check.

### What lint enforces

| Rule | Why | Decision |
|---|---|---|
| <!-- e.g. no-restricted-imports: firebase/firestore --> | | <!-- ENG-nnn --> |

## Local gates: when CI can't block a merge

If the repo's plan can't make `verify` a required check (free private repos can't), a red or
running check is only a warning. Two local gates replace it:

| Gate | What it does | Set up by |
|---|---|---|
| `.githooks/pre-push` | Runs the gate before every push; refuses the push if it fails | `git config core.hooksPath .githooks` (put it in the `prepare` script) |
| `scripts/merge-pr.sh <n>` | Waits for the PR's `verify` check; merges only on pass. A PR that changes protected files (AGENTS.md § protected) also needs a person to type `merge` at a terminal, so an agent can't merge it | — |

- **Merge through `scripts/merge-pr.sh`**, never `gh pr merge` or the web button. Docs-only
  PRs included.
- **Never `git push --no-verify`.**
- `merge-pr` watches `verify` by name, not all checks: third-party statuses can sit at
  "pending" forever.
- A fresh clone has no hook until setup runs: `git config core.hooksPath` should print
  `.githooks`.

If the repo moves to a plan with required checks, require `verify` and keep the hook anyway.

## Verifying a build

**A build command exiting 0 is not proof the build works.** After each build, check the
artifact itself:

```bash
# 1. The output exists and its key part (bundle, binary, image) is a plausible size.
# 2. It points at the environment you expect, and contains the code you just wrote
#    (grep for a string from the change).
```

## Generated files

Generated code goes stale without telling you. List every generated folder here with its
inputs and the command that regenerates it, and regenerate before a release build whenever
the inputs changed, or don't commit the output at all.

| Folder | Generated from | Command |
|---|---|---|

## Gotchas

<!-- Every build/deploy/platform quirk that bit once, with the symptom that identifies it. -->
