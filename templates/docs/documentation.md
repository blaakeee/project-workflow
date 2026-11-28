# {{PROJECT}} Documentation Map

> **Status is not documented here. It lives in GitHub Issues** (`gh issue list`). See
> CLAUDE.md § Status lives in GitHub Issues.

This file catalogs all project documentation by purpose. Update it in the same commit when a
doc is added, renamed, archived or removed.

---

## Foundational Docs (Start Here)

| File | Purpose | When to Update | Owner |
|------|---------|---|-------|
| [AGENTS.md](../AGENTS.md) | Rules every coding agent follows: gate, guardrails, docs, decisions, testing. Protected | When a workflow rule changes (with approval) | Tech Lead |
| [CLAUDE.md](../CLAUDE.md) | Claude Code entry point: imports AGENTS.md, adds stack, commands, architecture doc list. Protected | When the stack or the doc list changes | Tech Lead |
| [README.md](../README.md) | Quick start, setup, troubleshooting | When setup steps change | Tech Lead |
| [architecture/Philosophy.md](architecture/Philosophy.md) | Core design principles | When principles shift | Architects |

## Architecture & Design Decisions

| File | Purpose | When to Update | Owner |
|------|---------|---|-------|
| [architecture/ENG_DECISIONS.md](architecture/ENG_DECISIONS.md) | Engineering decisions (ENG-nnn), cited in code | When an ENG decision is added, refined or superseded | Architects |
| Decision Log: {{DECISION_LOG}} | Product/architecture decisions (ADR-nnn). Canonical; not mirrored elsewhere | When an ADR is added or superseded | Product/Tech Lead |

## Development & Operations

| File | Purpose | When to Update | Owner |
|------|---------|---|-------|
| [guides/BUILD_PROCESS.md](guides/BUILD_PROCESS.md) | The `verify` gate, CI, local gates, verifying a build | When build steps or gates change | Tech Lead |
| [guides/TESTING_GUIDE.md](guides/TESTING_GUIDE.md) | How the real build is tested; manual checks; release smoke check | When the test workflow changes | QA Lead |
| [guides/DEPLOYMENT.md](guides/DEPLOYMENT.md) | Where it runs, health, monitoring, spending caps, secrets' locations, changes made by hand | On every infrastructure change, when it's made | Tech Lead |

## Checklists & Templates

| File | Purpose | When to Use | Owner |
|------|---------|---|-------|
| [FEATURE_CHECKLIST.md](FEATURE_CHECKLIST.md) | Template worked through for every feature (tracked in the issue/PR, never committed filled-out) | Every new feature | Tech Lead |

## Archive

| File | Archived | Why | Replaced by |
|------|---------|---|---|
