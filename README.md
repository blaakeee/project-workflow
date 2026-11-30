# project-workflow

**An engineering workflow for building software with AI coding agents, packaged as a
Claude Code plugin.** It sets a repo up with one verify gate, merge-only-on-green,
guardrails that the *tools* enforce on Claude Code and Codex, status kept in issues rather than
markdown, decisions recorded when they're made, and the operations basics that are cheap on
day one and expensive to learn later.

It was extracted from **SiteKit**, a mobile field app for trade contractors (React Native,
Express, Postgres), built over several months with agents doing much of the typing. Every
rule here exists because its absence cost something. The incidents are written up in
[`docs/LESSONS.md`](docs/LESSONS.md).

---

## Why

Coding agents are fast, literal and forgetful. Three things kept going wrong:

1. **Rules written in prose got broken.** An agent reads `CLAUDE.md` and *chooses* to
   follow it. A rule change can ride inside a large diff unnoticed, and an uncommitted edit
   to an instruction file steers every later session before anyone has reviewed it.
2. **Status documents rotted, and agents built from them.** A markdown roadmap listed
   shipped work as unstarted and marked as done an endpoint that never existed.
3. **Operations were "for later".** The API was down for a week and nobody noticed for four
   days; a once-a-minute timer had burned through the database's free compute.

The workflow's answer is the same each time: **move the rule out of prose and into
something that runs.** That means a lint rule, a test, a hook, a gate or an issue label.

## What's in it

| Piece | What it does |
|---|---|
| **Skill: `project-workflow`** | *Set up* a repo from the templates (filling placeholders from what it finds), *audit* a repo against the principles, or *sync* a repo to the latest kit with a per-file diff you approve |
| **Skill: `record-decision`** | Records product/architecture decisions (ADRs) to the project's Decision Log, in Notion or in-repo, and engineering patterns (ENG entries) to `ENG_DECISIONS.md`, in the session they're made |
| **Skill: `record-lesson`** | Records a cross-project lesson in [`docs/LESSONS.md`](docs/LESSONS.md) *and* folds its day-one checklist into the templates, so the next project starts with the fix |
| **Hook: guard** | Before every file edit and shell command, in every repo: asks before an agent touches its own instruction files or merge gates, or runs a force push, `reset --hard`, `rm -rf` or a direct merge. Fails closed. A guardrail, not a security boundary (see below). [Tested](tests/test_guard.py) |
| **Hook: session start** | Warns when instruction files have uncommitted changes (they're already in force), and when a repo was set up from an older kit version |
| **Templates** | `AGENTS.md` rulebook (shared by Claude and Codex), `CLAUDE.md`, CI workflow, pre-push hook, merge script, label setup, Codex hook and rules, and docs for build, testing, deployment, ENG decisions, feature checklist and the doc catalog |
| **[`user/CLAUDE.md`](user/CLAUDE.md)** | A template for personal preferences that apply in every project (`~/.claude/CLAUDE.md`) |

## Principles

1. **One gate.** A single verify command runs locally, in the pre-push hook and in CI. If a
   check matters, it goes inside the gate, not in a doc asking people to remember it.
2. **Merge only on green**, enforced locally when the GitHub plan can't require checks.
3. **Agent rules are requests; hooks enforce them.** Each agent gets a layer its own tool
   enforces, and the secondary agent is never looser than the primary.
4. **Status lives in issues; docs say what's true and why.** No roadmaps, plans, completion
   reports or checklists in markdown.
5. **Doc updates are table-driven and mandatory.** A change that matches a row updates that
   doc in the same commit. New files are created only on named triggers.
6. **Decisions are recorded when made** and are final; conflicts are flagged, not
   re-litigated mid-session. Old decisions are kept, with a dated status line.
7. **Test what ships, where it runs.** A 0 exit code isn't proof; unticked means unverified;
   a rule a test can check never waits for a manual pass.
8. **Operations start on day one:** health that reports the commit, an outside monitor,
   spending caps, and every manual server change written down.

### How the guardrails are layered

| Layer | Claude Code | Codex |
|---|---|---|
| Written rule | `AGENTS.md`, imported by `CLAUDE.md` | `AGENTS.md` |
| Per-path permissions | `ask` / `deny` in `.claude/settings.json` | none: no per-file ask |
| Every edit and shell command | this plugin's `PreToolUse` hook → **asks** | `.codex/hooks.json` → the same script → **refuses** |
| Command prefixes | `deny` rules | `.codex/rules/default.rules` |

| Merge | `scripts/merge-pr.sh`: a PR that touches protected files needs a person at a terminal | same |

One script ([`hooks/guard_protected.py`](hooks/guard_protected.py)) serves both agents, so
their lists can't drift apart. It only protects paths inside the current repo, and a project
can add its own in `.protected-paths`.

**These are guardrails, not a security boundary.** The hook reads command text, by word
and by pattern, so it catches `git -C dir push -f` and `sh -c '…'` but not a path hidden in a
shell variable or a script written in one step and run in the next. The Codex copy lives in
`.codex/`, which a determined agent could edit once past it. It stops the ordinary mistake;
the boundaries are the agent's sandbox and a person reviewing protected-file diffs, which
`merge-pr.sh` enforces. CI templates use a read-only `GITHUB_TOKEN` and SHA-pinned actions,
kept current by Dependabot.

## Install

Requires [Claude Code](https://claude.com/claude-code), `git`, `python3` and, for setup, the
GitHub CLI (`gh`).

```bash
claude plugin marketplace add blaakeee/project-workflow
claude plugin install project-workflow@project-workflow
```

Or from a local clone, which is handy while editing the kit:

```bash
git clone https://github.com/blaakeee/project-workflow ~/Projects/project-workflow
claude plugin marketplace add ~/Projects/project-workflow
claude plugin install project-workflow@project-workflow
```

Optionally copy [`user/CLAUDE.md`](user/CLAUDE.md) to `~/.claude/CLAUDE.md` and edit it.

## Use

In any repo, in Claude Code:

| Say | Happens |
|---|---|
| "set up the workflow" | Reads the repo, asks only what it can't infer, installs and merges the templates, wires the hooks, runs the gate, opens a PR |
| "audit this repo against the workflow" | Lists gaps against each principle; offers to file them as issues |
| "sync the workflow" | Diffs the repo against the current kit, file by file; applies only what you approve |
| "let's go with X" / "record this decision" | An ADR or ENG entry, numbered and cross-referenced |
| "that's a lesson for every project" | A new L-entry, folded into the templates |

## Layout

```
.claude-plugin/        plugin.json, marketplace.json (this repo is its own marketplace)
skills/                project-workflow, record-decision, record-lesson
hooks/                 hooks.json, guard_protected.py, session_start.sh
templates/             files copied into a project at setup
docs/LESSONS.md        the lessons the templates encode
user/CLAUDE.md         personal-preferences template
tests/                 guard tests
scripts/check.sh       this repo's own gate (CI runs the same)
```

## Developing the kit

`sh scripts/check.sh` is the gate: it runs the guard tests (also under macOS's system Python,
which is what hooks often get), checks that the JSON and shell scripts parse, that the version agrees
across `plugin.json`, `marketplace.json` and the `templates/AGENTS.md` marker, that every
template placeholder is documented in the setup skill, and that no email address slipped in.

Changing a template or rule: bump the version in all three places, so synced projects can
see they're behind. Git history is the changelog.

## License

MIT
