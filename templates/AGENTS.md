<!-- project-workflow v1.2.0. Shared rulebook for every coding agent: Codex reads this file,
     Claude Code reads it through `@AGENTS.md` in CLAUDE.md. Replace every {{…}} placeholder.
     Delete OPTIONAL blocks that don't apply; don't leave them half-true. -->

# {{PROJECT}}: agent rules

Project description, stack and commands live in CLAUDE.md (Claude) and README.md (people).
This file holds the rules every agent follows.

## Agent instruction files are protected

Do not edit `CLAUDE.md`, `AGENTS.md` (any copy, at any depth), `.claude/`, `.codex/`,
`.githooks/`, `scripts/merge-pr.sh` or anything listed in `.protected-paths` without explicit
approval in the current conversation. Show the proposed diff and wait, even when another rule
here requires the update. Approval covers only that diff. If you can't get approval, leave
the file unchanged and put the proposed change in your final message.

A hook enforces this for each agent (Claude asks, Codex is refused), and
`scripts/merge-pr.sh` won't merge a change to these files without a person at a terminal.
The hook reads command text, so it is a guardrail, not a wall: don't look for ways around
it. See [ENG_DECISIONS.md](docs/architecture/ENG_DECISIONS.md) § Agent guardrails.

**Uncommitted edits count.** Agents load these files from disk, so a change nobody reviewed is
already in force. At the start of a session, run `git status` on them and tell the user if
any have changed.

## Working with more than one coding agent

Agents running in parallel must not edit the same working tree. Give each its own Git
worktree and branch. Before making changes, check the worktree's branch and status; preserve
existing changes, and never switch branches or overwrite another agent's work.

Separate worktrees don't isolate shared resources: coordinate ports, simulators, databases,
credentials, GitHub issues and deployments. Never run a migration, deployment or other
externally visible operation without the user's direction.

## Gate: one command, run everywhere

`{{VERIFY_CMD}}` is the gate: typecheck, build, lint, tests. CI runs exactly the same
command (`.github/workflows/verify.yml`), and so does the pre-push hook. If a check matters,
it goes inside `{{VERIFY_CMD}}`, not in a doc asking people to remember it.

**Merging:** only with `scripts/merge-pr.sh <n>`, which waits for the CI `verify` check and
refuses on red. Never `gh pr merge` or the web button, and never `git push --no-verify`.
Details: [BUILD_PROCESS.md § Local gates](docs/guides/BUILD_PROCESS.md).

**Lint is architecture enforcement.** When a decision bans a pattern (an import, an API, a
style), enforce it with a lint rule and cite the decision in the rule's message. A ban that
lives only in prose will be broken.

**Don't bypass the checker.** No `@ts-ignore`, `any`, `# type: ignore` or disabled lint rules
to get green. Fix the cause.

**A command exiting 0 is not proof.** After a build, verify the artifact itself
(BUILD_PROCESS.md § Verifying a build) before handing it to anyone.

## Hard constraints

- **Secrets never ship in a client.** Anything in a browser bundle or app binary is public.
  Paid or privileged API calls go through the server, which holds the key.
- **Every pay-per-use service gets a cap or usage alert** before real traffic, and **nothing
  polls a metered service on a fixed timer**. Wake background work when it's due.
- **Build and start are defined in the repo** (Dockerfile or config file); a host
  dashboard's command fields stay empty.
- Don't add dependencies or install anything globally without flagging it first.

<!-- OPTIONAL: pre-launch. The launch cut-over issue deletes this block as its last step. -->
## Until launch: all data is test data

> **Expires at launch.** Issue **#{{LAUNCH_ISSUE}}** (launch cut-over) deletes this section
> as its last step. Once launched, don't apply it.

Everything in the database today was created for testing. When a fix leaves old rows wrong,
**fix the code going forward only**. No backfills, cleanup scripts or data migrations for old
rows, and no issues for them. Say "old rows are pre-launch test data" in the commit message.
Schema migrations are still needed; this rule covers repairing data only.
<!-- /OPTIONAL -->

## Status lives in GitHub Issues, not in markdown

**Docs explain decisions. Issues track status and work.** `gh issue list` is the single list
of what is still open. A doc may state what is *true today*; it must not carry a task list.

**Before starting work in an area, check what is already known:**

```bash
gh issue list --label "area:<x>"
gh issue list --label p0-launch-blocker
gh issue view <n>
```

**When you find a problem you are not fixing now, file it** rather than leaving it in prose
that only exists in one conversation:

```bash
gh issue create --title "..." --label "area:x,type:gap,p2" --body "..."
```

Labels: `area:*` (where), `type:bug|gap|verify|decision` (what kind),
`p0-launch-blocker|p1|p2` (when), `needs:manual-check` (merged, but a person hasn't yet
watched it work on the real build).

**When a commit closes an issue, say so** (`Closes #12`). An issue list nobody closes rots.

An issue is a **pointer plus acceptance criteria**; design detail stays in the architecture
doc and the issue links to it.

## Decisions: two sequences, two prefixes

**Different documents, different scopes. `ADR-005` and `ENG-005` are unrelated.**

| Prefix | Lives in | Scope |
|--------|----------|-------|
| **ADR-nnn** | Decision Log: {{DECISION_LOG}} | Product, company and architecture decisions. Also PDR- (product) and DDR- (design) |
| **ENG-nnn** | `docs/architecture/ENG_DECISIONS.md` | Engineering patterns code must follow. Cited in code comments |

**Record decisions when they are made, not later** (`record-decision` skill): ADRs to the
Decision Log in the same session, ENG entries in the commit that implements them.

Recorded decisions are **final**. Don't re-evaluate them mid-session. If code or a request
conflicts with one, flag it with a `TODO: ARCH QUESTION` comment and ask. If the Decision
Log is unreachable, ask; never guess at a decision's content. Old decisions are never deleted
or reworded: they get a dated status line (`Superseded by ADR-x, <date>`).

## Documentation practices

All docs are cataloged in [docs/documentation.md](docs/documentation.md). **Only README.md,
CLAUDE.md and AGENTS.md belong at the repo root**; every other `.md` goes under `docs/`.

These rules are not optional and don't depend on judgment about whether a change is "big
enough". Apply every row that matches, in the same commit as the code change.

### Required doc action per change

| If the change… | You must… |
|---|---|
| Changes any code | Write a commit message body: what changed, why, and anything deliberately not done. Reference issues it touches; `Closes #n` when it finishes one |
| Changes behavior, data model, API contract or workflow | Rewrite the section of the architecture doc that covers it so it's true. Don't append corrections below stale text |
| Touches code no doc covers | Add a section to the closest architecture doc. If none fits, create one (next table) |
| Plans a feature for the current release | Open an issue (`area:*`, `type:gap`, priority) before writing code, linking its architecture doc |
| Plans a feature for a later release | Add its design to `docs/{{NEXT_VERSION}}/FEATURES_ROADMAP.md` (design only, no status) |
| Finishes, unblocks or changes the scope of tracked work | Update or close the issue. Never record status in a markdown file |
| Merges work whose acceptance needs a person watching the real build | Add `needs:manual-check` to its issue. A rule a test can check gets a test instead (TESTING_GUIDE.md § Manual checks) |
| Makes or changes an engineering decision | Add or amend the entry in `docs/architecture/ENG_DECISIONS.md` |
| Makes or changes a product/architecture decision | Add or amend the ADR in the Decision Log (`record-decision`) |
| Leaves something unresolved (known bug, open question, deferred fix) | Open an issue. If it blocks launch, label it `p0-launch-blocker` |
| Uncovers a gotcha that will bite again (deploy, build, platform quirk) | Add it to the doc for that area (`BUILD_PROCESS.md`, `DEPLOYMENT.md`) |
| Changes anything on a server or host by hand | Record it in `docs/guides/DEPLOYMENT.md` when you make it |
| Adds, renames, archives or removes a `.md` file | Update its row in `docs/documentation.md` |

### When to create a new `.md` file

Create a new file **only** for these, and **always** for these:

| Trigger | File |
|---|---|
| New feature in an area no architecture doc covers | `docs/architecture/{feature}/ARCHITECTURE.md`: workflow, data model, constraints, ENG/ADR refs. Written before implementation |
| New service (adapter, sync, provider) | `docs/architecture/{service}/ARCHITECTURE.md`: invariants and data flow. If it only serves one feature, a section in that feature's doc instead |
| An existing doc would have to absorb a second, unrelated topic | Split: new doc for the new topic |

Never create a file for: completion reports or build summaries (`*_COMPLETE.md`,
`*_SUMMARY.md`), devlogs or session notes, session handoffs, per-session prompts, plans or
drafts, test-run results, or any checklist or task list. That content goes in the commit
message, an issue, the Decision Log, or the architecture doc it describes.

### Before editing docs

Check which branch holds current work and whether anything is stashed
(`git for-each-ref --sort=-committerdate refs/heads | head`, `git stash list`). Editing docs on
a stale branch rewrites them back to an old truth.

### End of every session that changed code

Report, in the final message: each doc updated, each doc or issue created or closed, each
decision recorded, and for any matching row above where nothing was changed, why. No silent
skips.

### Keeping the set lean

- Superseded or one-off docs move to `docs/archive/` with an ARCHIVED banner, never deleted.
  Before archiving, fold anything still true into the doc that owns the area.
- One topic, one doc. If two docs cover the same thing, merge them.
- Change history is `git log`, not a markdown file.
- Credentials: `docs/guides/DEPLOYMENT.md` records **where** each secret lives, never a value.

## Debugging and verification

- **Root cause first.** Reproduce a bug and state its cause before changing code. Try one fix
  at a time. After three failed fixes, stop and ask.
- **Prove bug fixes.** Where a test can cover it, write one that fails before the fix and
  passes after. Otherwise, say how you checked it.
- **Evidence before "done".** Run `{{VERIFY_CMD}}` after the last code change and report the
  result. Say what you couldn't check, especially anything that needs {{REAL_ENVIRONMENT}}.
- **Check review comments.** Confirm each finding against the code before acting on it. Push
  back on wrong ones, and don't add unused features.

## Testing

Full procedure: [TESTING_GUIDE.md](docs/guides/TESTING_GUIDE.md). The rules:

- **Test the artifact users get, against the environment they hit.** Dev servers hide
  build-time config, bundling and network differences.
- **Know what's running.** Everything deployed reports its commit (`/health`, an About
  screen). When a fix is "still broken", first confirm the build under test contains it.
- **Before handing a build to anyone**, run the release smoke check in TESTING_GUIDE.md.
- **Unticked means unverified, not unbuilt.** A verification box is ticked when a person has
  watched it work on the real build. **Never tick one from a terminal.**
- **A test failure is an issue**, not a note. Test passes live in `type:verify` issues.

## Adding a feature

1. **Read architecture first.** `docs/architecture/` and the Decision Log.
2. **Document the plan.** Open the issue (this release) or add the design to
   `FEATURES_ROADMAP.md` (later). For a new area, write its architecture doc first.
3. **Work through `docs/FEATURE_CHECKLIST.md`.** Track it in the issue or PR; don't commit a
   filled-out copy.
4. **Keep docs in step with the code** in each commit, not at the end.
5. **Propose a CLAUDE.md/AGENTS.md change** if agents must read a new doc before working in
   that area (it's protected: show the diff).

**A feature isn't complete until its docs are updated and its issue is closed.**

## Before launching a version

1. **Read the blockers:** `gh issue list --label p0-launch-blocker`
2. **Work the verification pass:** issue **#{{VERIFY_ISSUE}}**
3. **Unticked means unverified.** Never tick a box from a terminal.
4. **File what you find** with `gh issue create`; don't start a markdown checklist.
5. **Do the cut-over:** issue **#{{LAUNCH_ISSUE}}**
6. **Sign-off** is gated on `p0-launch-blocker` closing, not on a tidy list.

<!-- OPTIONAL: only when clients and server deploy on different cadences (mobile app, CLI, SDK). -->
## Client/server version skew

Clients update slower than the server, so **API responses are additive only**: never rename
or remove a field. When a client starts relying on new server behaviour, bump
`API_CONTRACT_VERSION` and **deploy the server before shipping the client**. `/health` reports
what's live; the client checks it and says so when the server is too old. New fields on
shared types that older cached data may lack must be optional.
<!-- /OPTIONAL -->
