# Testing Guide

**How {{PROJECT}} is tested: {{REAL_ARTIFACT}} against {{REAL_ENVIRONMENT}}.** Not the dev
server.

Use the dev loop for layout, copy and fast iteration. **Verify behaviour on the real build.**
List here every way the dev loop differs from what users run (build-time config, bundling,
network policy, offline, auth on a clean install), because those are the bugs dev can't show.

| Area | Why only the real build is a real test |
|---|---|
| <!-- e.g. Anything offline --> | <!-- e.g. Airplane mode also kills the dev server --> |

**When a fix is "still broken"**, first confirm the build under test contains the fix (build
id, commit in `/health`, bundle contents). This has cost whole days before. Everything
deployed reports its commit so this takes seconds.

A test pass and its results live in a GitHub issue labelled `type:verify`, not here. This
file is the standing procedure; a pass is a session artifact.

---

## Build, verify, install

```bash
# 0. The server the build needs must already be live (check /health).
# 1. Everything green:
{{VERIFY_CMD}}
# 2. Build.
# 3. Verify the artifact. Exit code 0 is not proof; check the thing itself.
```

## Naming test data

Name test records so they are findable and obviously disposable: `smoke <date>`,
`test <issue#> <what>`.

## Release smoke check

**Run on every release build before anyone else installs it.** About ten minutes. It isn't a
full test pass; it covers the flows where a regression costs hours, money or data and that
`verify` can't reach.

| # | As | Do | Passes when |
|---|---|---|---|
| 1 | | Launch the new build | |

A failure is an issue (`gh issue create`), not a note. If the build ships anyway, name the
failed step in the release PR.

## Manual checks

**The queue is the label, not a list.** An issue whose code is merged but that nobody has
watched working on the real build carries `needs:manual-check`. Add it when the PR merges;
remove it when a recorded pass watched it work. Nothing else holds the queue: punch lists
in markdown go stale because someone has to remember to update them.

```bash
gh issue list --label needs:manual-check
```

**A manual check is for what only the real build can show.** Before an item goes on the
queue, ask whether it tests a *rule* (what a value prints, who may write a field, which
cache is read) or the *real thing* (it draws on screen, a notification arrives, the camera,
offline, two devices). A rule becomes a test inside `{{VERIFY_CMD}}`; put it in a plain
module beside the UI so it's testable. Only the "it shows up" half stays manual.

**Running a pass:** deploy the server and check `/health`, build and install the release,
open a `type:verify` issue titled `Test pass <date> (build <sha>)` listing the queued items,
work through them, tick what passed, file a `type:bug` for each failure (what you did, what
you saw), and remove `needs:manual-check` from issues whose checks all passed.

## Release review

Expensive or rate-limited reviewers (CodeRabbit etc.) run **once per release**, on a
`{{DEFAULT_BRANCH}} → release` PR, after the smoke check passes. Never on ordinary PRs.
Fix findings in ordinary PRs; findings you're leaving go in issues. Merge the release PR with
`scripts/merge-pr.sh`.

## Common problems

<!-- symptom → cause → fix, added the first time each one bites -->
