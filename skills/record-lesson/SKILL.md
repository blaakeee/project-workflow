---
name: record-lesson
description: Record an engineering lesson that holds across every project — the rule, the incident that taught it, and a day-one checklist — in the project-workflow kit's docs/LESSONS.md (L-nnn), then fold its checklist into the kit's templates. Use when the user says "that's a lesson", "record this lesson", "add it to the lessons", "remember this for every project", "I should have done this from the start", or after a post-mortem, outage or costly mistake whose fix isn't specific to this project.
---

# Record a lesson

A **decision** belongs to one project (`record-decision`). A **lesson** is true for every
project: it came from an incident, and the next project should start with its fix already in
place. Lessons live in the kit, so every project set up or synced from the kit gets them.

## 1. Is it a lesson?

All three must hold, or it's a project decision or a gotcha in that project's docs:

- It came from something that actually happened (an outage, a lost day, a near miss).
- It would hold in a project with a different stack and a different product.
- There's something concrete to do on day one of the next project.

If the user said it's a lesson, record it. If you're inferring one, ask in one line first.

## 2. Write it

The kit root is two directories above this file. Append to `docs/LESSONS.md` with the next
L-number, add it to the index table at the top, and keep the format:

```
## L-NNN: <The rule, stated as advice>

**Applies to:** <which projects>.

**The rule**

- **<Bold rule.>** <One or two sentences of why.>

**What happened.** <The incident, concretely: what broke, how long, why nobody noticed.
No hostnames, keys, customer data or private URLs: the kit may be public.>

**Day one**

- [ ] <Checkable action>
```

Write in the user's words where they gave them. Keep it short; the incident detail lives in
the project's own ADR, which you can name ("SiteKit ADR-047") without linking.

If the user keeps a personal lessons page elsewhere (their `~/.claude/CLAUDE.md` says where),
mirror the entry there too.

## 3. Fold it into the kit

A lesson nobody applies is a story. In the same change, make the day-one list real:

| The day-one item is… | Put it in |
|---|---|
| A rule agents must follow | `templates/AGENTS.md` (Hard constraints, or the section it belongs to) |
| Something to fill in at setup | `templates/docs/guides/DEPLOYMENT.md`, `BUILD_PROCESS.md` or `TESTING_GUIDE.md` |
| A per-feature check | `templates/docs/FEATURE_CHECKLIST.md` |
| Something a hook or script can check | `hooks/` or `templates/scripts/`, with a test in `tests/` |
| Something to audit for | `skills/project-workflow/SKILL.md` § Audit |

Then bump the minor version in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`
and the marker on line 1 of `templates/AGENTS.md`, run `scripts/check.sh`, and commit in the
kit repo with a body naming the lesson and the incident. Ask before pushing.

## 4. Tell the user

One line: the L-number, where it was folded in, and that other projects pick it up on their
next "sync the workflow".
