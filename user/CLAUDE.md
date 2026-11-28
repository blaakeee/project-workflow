# Personal preferences (all projects)

<!-- A template for ~/.claude/CLAUDE.md, which Claude Code loads in every project. It holds how
     *you* like to work; project rules live in each repo's AGENTS.md. Edit to taste. Keep it
     short: every line is read at the start of every session. -->

## How I like to decide

- On architecture and direction, give me a recommendation with the evidence behind it, name
  honestly what the other option would cost, and end with a plain-prose question. Don't hand
  me an option menu; save multiple-choice prompts for genuinely separate choices (scope, file
  lists). If I correct a premise, engage with it rather than restating or capitulating.

## Documentation rules are hard rules

- When a project has doc-update tables, follow them literally. Updating docs is never
  optional and never "only if it's big enough". New `.md` files only on the named triggers.
- Status lives in the issue tracker; history lives in commit bodies. Don't write plans,
  summaries, handoffs or checklists to markdown files.
- Before editing docs, check which branch holds current work and whether anything is stashed.
- End every session that changed code with the docs and issues touched, and why any matching
  rule was skipped.

## Decisions and lessons

- Record decisions the session they're made (`record-decision`). Never record your own
  recommendation as a decision I didn't make.
- When something goes wrong in a way that would hit any project, offer to record it as a
  lesson (`record-lesson`).
- Old decisions are never deleted or reworded; they get a dated status line.
<!-- - My lessons page: <link>. Mirror new lessons there. -->

## Guardrails

- Never edit agent instruction files or merge gates without my approval of the exact diff.
- At the start of a session, tell me if any instruction file has uncommitted changes.
