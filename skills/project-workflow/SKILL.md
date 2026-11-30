---
name: project-workflow
description: Set up, audit or sync a repo against the project-workflow kit — one verify gate run locally, pre-push and in CI; merge-only-on-green; agent guardrails for Claude Code and Codex; status in GitHub Issues, never markdown; table-driven doc rules; decisions recorded when made; day-one operations (health, monitoring, spending caps); real-build testing. Use when the user says "set up the workflow", "bootstrap this project", "apply the usual rules", starts a new project, asks to audit a repo against the workflow, or says "sync the workflow" / "update this project to the latest kit".
---

# Project workflow

The kit root is two directories above this file (`../../` from `skills/project-workflow/`).
It holds `templates/` (files copied into a project), `hooks/guard_protected.py` (the one guard
script both agents use), `docs/LESSONS.md` (the lessons the templates encode) and
`.claude-plugin/plugin.json` (the kit version).

## Principles, so you can adapt rather than copy blindly

1. **One gate.** A single verify command; CI, the pre-push hook and people all run the same
   one. Rules that matter become lint rules or tests inside it.
2. **Merge only on green**, enforced locally when the GitHub plan can't.
3. **Agent rules are requests; hooks enforce them.** Instruction files and gates are
   protected for every agent, by the tool, not just in prose.
4. **Status lives in issues; docs say what's true and why.** No roadmaps, checklists,
   completion reports, plans or session notes in markdown.
5. **Doc updates are mandatory and table-driven**; new `.md` files only on named triggers.
   Rewrite stale sections, never append corrections. History is commit bodies.
6. **Decisions are recorded when made** (`record-decision`) and are final; conflicts are
   flagged, not re-litigated.
7. **Test the real artifact** against the real environment; a 0 exit code is not proof;
   unticked means unverified; failures are issues.
8. **Operations start on day one:** health that reports the commit, an outside monitor,
   spending caps, every manual server change written down.
9. **Expiring rules name the issue that deletes them.**

## Mode 1: Set up a repo

1. **Look before asking.** Read README, any CLAUDE.md/AGENTS.md, manifests, CI, default
   branch (`git symbolic-ref refs/remotes/origin/HEAD`), `gh repo view`, labels, docs. Check
   `git status`, `git stash list` and recent branches so you don't build on a stale tree.
2. **Fill the placeholders** from what you found. Ask only for what the repo can't tell you,
   in one plain-prose message with your recommendation for each (don't use option menus):

   | Placeholder | Source |
   |---|---|
   | `{{PROJECT}}` | repo / README |
   | `{{VERIFY_CMD}}` | Compose from existing scripts (typecheck + build + lint + test). If none exist, propose a `verify` script |
   | `{{DEFAULT_BRANCH}}` | git |
   | `{{DECISION_LOG}}` | Ask. A Notion page URL, or `docs/architecture/DECISION_LOG.md` if they don't use Notion |
   | `{{NEXT_VERSION}}` | e.g. `v2` |
   | `{{LAUNCH_ISSUE}}`, `{{VERIFY_ISSUE}}` | Create these issues (cut-over, verification pass) if pre-launch; otherwise delete the sections that use them |
   | `{{REAL_ARTIFACT}}`, `{{REAL_ENVIRONMENT}}` | What users run, and where ("a release APK on a real phone" / "the deployed API") |
   | `{{TODAY}}` | today's date |

   Replace only these exact names. `${{ github.ref }}` in `verify.yml` is GitHub Actions
   syntax; leave it.
3. **Merge, don't overwrite.** For any target that exists, read it, merge the template's
   sections in, and keep project-specific content.
   - `AGENTS.md` is the shared rulebook. If the project's CLAUDE.md already holds workflow
     rules, move them into AGENTS.md and replace them with `@AGENTS.md`, de-duplicating.
     Keep the `<!-- project-workflow vX -->` marker on line 1: sync and the session-start
     hook read it.
   - Never clobber an existing CLAUDE.md. Add `@AGENTS.md` near the top.
4. **Copy the rest** from `templates/`: `docs/documentation.md` (add a row for every existing
   doc), `docs/architecture/ENG_DECISIONS.md` (keep ENG-001; renumber if the project already
   has entries), `docs/FEATURE_CHECKLIST.md`,
   `docs/guides/{BUILD_PROCESS,TESTING_GUIDE,DEPLOYMENT}.md`, `.githooks/pre-push`,
   `scripts/merge-pr.sh`, `scripts/setup-labels.sh`, `.github/workflows/verify.yml` (swap the
   toolchain step for the repo's language, pinning any new action to a full commit SHA with
   its version in a comment; keep `permissions: contents: read`), `.github/dependabot.yml`, `.claude/settings.json` (merge permission lists),
   `.codex/hooks.json`, `.codex/rules/default.rules`, and copy the kit's
   `hooks/guard_protected.py` to `.codex/hooks/guard_protected.py`. `chmod +x` hooks and
   scripts. Create `docs/archive/` only when the first doc is archived.
   Skip `.codex/` only if the user says they never use Codex.
5. **Wire the git hook:** add `git config core.hooksPath .githooks` to the install/prepare
   step (npm `prepare`, a Makefile `setup` target) and run it once.
6. **Labels:** `scripts/setup-labels.sh <areas...>` with areas from the repo's top-level
   structure. This writes to GitHub, so confirm the area list first.
7. **Day-one operations.** Walk the checklists in the kit's `docs/LESSONS.md` that apply
   (anything deployed: L-001 to L-005; mobile/CLI client: L-008; any client: L-009). Fill in
   what you can in `DEPLOYMENT.md`; file one issue per unchecked item (`type:gap`, `p1`,
   or `p0-launch-blocker` for monitoring and caps).
8. **Philosophy.md** (recommend it): `docs/architecture/Philosophy.md` with the project's
   4–6 core principles, a "What this means for development" question list, and a "When you
   disagree" section ("name the concrete harm, not 'that's not how we do things'"). Draft it
   from the conversation; never invent principles the user hasn't stated.
9. **Test the guardrails.** Pipe a protected edit through the copied guard
   (`echo '{"tool_name":"apply_patch","tool_input":{"command":"*** Update File: AGENTS.md"}}' | python3 .codex/hooks/guard_protected.py codex; echo $?` → 2).
   Tell the user plainly that the hook is a guardrail, not a security boundary: the
   boundaries are the agent's sandbox and their own review of protected-file diffs, which
   `scripts/merge-pr.sh` asks for at the terminal.
10. **Run `{{VERIFY_CMD}}`** and report honestly if it fails. The gate must start green or the
    hook blocks every push.
11. **Commit on a branch**, body saying what was installed, the kit version, and what was
    deliberately left out. Open a PR; ask before pushing.
12. **Report:** files created or merged, placeholders still unfilled, issues and labels
    created, sections deleted as not applicable.

## Mode 2: Audit a repo

Check each principle and report gaps as a list, then offer to file them as issues:
markdown files carrying status or plans, `.md` files at the root besides README/CLAUDE/AGENTS,
no single gate, CI running something different from local, no merge gate, instruction files
with uncommitted changes or no tool-enforced protection, Codex present without its hook,
decisions living only in chat, PR threads or stray plan files, stale docs with appended
corrections, `/health` that doesn't report the commit, no outside monitor, paid services
without caps, workflows with unpinned actions or no `permissions:` block, fixed-interval timers against metered services, secrets in client env prefixes.

## Mode 3: Sync a repo to the current kit

1. Read the project's version from the marker on line 1 of `AGENTS.md`, and the kit's from
   `.claude-plugin/plugin.json`. If the kit is a git repo, `git log` between the two version
   tags shows what changed and why; read it.
2. For each template file, diff the project's copy against the template **section by
   section**, ignoring filled placeholders and project-specific additions. Classify each
   difference: *kit improved* (offer it), *project adapted on purpose* (keep), or *project
   improved* (offer to upstream it to the kit; see below).
3. `.codex/hooks/guard_protected.py` should match the kit's `hooks/guard_protected.py`
   exactly; it's code, not a template.
4. Show the proposed changes as one diff per file. Protected files (`AGENTS.md`, `CLAUDE.md`,
   `.claude/`, `.codex/`, `.githooks/`, `scripts/merge-pr.sh`) need explicit approval of that
   diff. Apply only what's approved, bump the marker, and commit on a branch.

**Upstreaming.** When a project's rule has improved in a way that isn't project-specific,
propose the change to the kit repo itself (its path is in the plugin's install location or
the user knows it): edit the template, add a test if it's code, bump the version in
`.claude-plugin/plugin.json` and `marketplace.json`, and commit there.
