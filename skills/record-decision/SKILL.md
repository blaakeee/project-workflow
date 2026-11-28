---
name: record-decision
description: Record a product, architecture or engineering decision the moment it is made — ADRs (also PDR/DDR) to the project's Decision Log (Notion or in-repo), ENG entries to docs/architecture/ENG_DECISIONS.md. Use automatically, without being asked, whenever the user settles a direction in conversation ("let's go with X", "decided", "we'll do Y instead", "supersede", "that's the rule from now on"), when a design choice is made while implementing, or when the user says "record/log this decision", "add an ADR", "write this up in Notion" or "add it to the decision log". Also use to supersede or amend an existing decision.
---

# Record a decision

Decisions lost in chat get re-litigated. Record them in the session they're made.

## 1. Classify

| Kind | Prefix | Where |
|---|---|---|
| Product, company, architecture (what we build, hosting, data ownership, scope) | **ADR** (or **PDR** product, **DDR** design) | The Decision Log named in the project's AGENTS.md/CLAUDE.md § Decisions: a Notion page, or `docs/architecture/DECISION_LOG.md` |
| Implementation pattern code must follow, cited in code comments | **ENG** | `docs/architecture/ENG_DECISIONS.md` |

Some decisions need both: the ADR says *what*, the ENG entry says *how code enforces it*.
Cross-reference them. ADR and ENG numbers are unrelated sequences.

## 2. Is it actually decided?

- The user stated it, or explicitly agreed to your recommendation: **record it**, then tell
  them in one line with the link.
- You're inferring a decision from implementation work, or the user is still weighing it:
  **don't record yet.** Say "This looks like a decision worth an ADR: <one line>. Record it?"
- Never record your own recommendation as a decision the user didn't make.

## 3. Write the ADR

1. Find the Decision Log in the project's AGENTS.md or CLAUDE.md. If there isn't one,
   **ask**; never guess a page. If the project has none, offer a Notion page (ask where it
   should live) or `docs/architecture/DECISION_LOG.md`, and propose adding it to AGENTS.md
   (a protected file: show the diff).
2. **Notion:** fetch the page (`notion-fetch`). More than one Notion connection may exist
   (a claude.ai connector and a local `notion` MCP server); if one fails, try the other
   before saying Notion is unreachable. Large logs come back as a file; read it with a
   script rather than in full. **Repo file:** read it.
3. **The log's own conventions win.** If the page already has a prefix (`DEC-`, `ADR-`),
   an entry format, or an ordering rule ("newest first, above this line"), follow it exactly,
   and use that prefix wherever this skill says ADR. The format below is only for a new or
   empty log.
4. Take the **next number** after the highest one on the page (numbers are allocation order,
   not chronological). Check that the decision isn't already recorded; if it is, amend it
   instead.
5. Insert it where the log says new entries go, or at the end if it doesn't say (in Notion,
   `notion-update-page` inserting, never rewriting the page; in the repo, in the commit that
   implements it, or a docs commit). Format for a new log:

   ```
   ## ADR-NNN: <Title stated as the decision>
   **Status:** Accepted   **Date:** YYYY-MM-DD
   **Supersedes / Amends:** ADR-xxx (or —)   **Tracked in:** #issue (or —)

   ### Context
   ### Decision
   ### Rationale
   ### Consequences
   ### Rejected alternatives
   ```

   Write in the user's terms; quote their reasoning where they gave it. Keep it short. The
   ADR is the *why*; the architecture doc holds the detail.
6. **Superseding:** set the old ADR's Status to `Superseded by ADR-NNN (date)` in place, and
   say what it superseded in the new one. Never delete or reword the old entry; old
   decisions are kept for the chain of reasoning. Outdated ones get a dated status line
   ("Deferred, not v1", "Obsolete", "Amended YYYY-MM-DD: …").

## 4. Write the ENG entry (repo)

Use the template at the bottom of `ENG_DECISIONS.md`: next number, add it to the table of
contents, and include an **Enforcement** line (lint rule, test, server check, or "convention
only"). It goes in the same commit as the code that implements it. Amend in place with an
`Amended YYYY-MM-DD:` line; never renumber.

## 5. Follow-through (same session)

- Update the architecture doc that the decision changes: rewrite the section so it's true.
- Propose an update to the "key decisions" list in CLAUDE.md/AGENTS.md if code will cite
  this one often (protected: show the diff).
- If the decision came from an incident and would hold in **any** project, offer to record
  it as a lesson too (`record-lesson`).
- If the decision creates work, open an issue (`type:decision` if it records an open
  question, `type:gap` for the work) and put its number in **Tracked in**.
- If it bans a pattern, propose the lint rule.
- Update any auto-memory that records the last ADR number.
- Mention every recorded decision in the end-of-session report.
