# Feature Checklist Template

Work through this for every new feature. Mark items N/A rather than skipping them. Track
progress in the feature's issue or PR. **Don't commit a filled-out copy.**

---

## 1. Design & decisions

- [ ] Issue opened (this release) or design added to `FEATURES_ROADMAP.md` (later release)
- [ ] Architecture doc: new `docs/architecture/{feature}/ARCHITECTURE.md` for a new area, or the existing area doc extended
  - [ ] Problem statement & rationale
  - [ ] Data model / schema changes
  - [ ] API contract (if it crosses a boundary)
- [ ] Checked against existing ADRs (Notion) and ENG entries; conflicts flagged, not re-decided
- [ ] New decisions recorded (`record-decision`): ADR in Notion and/or ENG entry

## 2. Implementation

- [ ] Business rules enforced server-side / in the data layer, not only in the UI
- [ ] Permission gating: who may do this?
- [ ] Error paths produce actionable messages
- [ ] Offline / retry / idempotency (if the action can be replayed)
- [ ] New fields that old cached or stored data may lack are optional
- [ ] Pattern bans backed by a lint rule
- [ ] No secret reaches the client; paid APIs called only from the server
- [ ] New paid service: cap or usage alert set, recorded in DEPLOYMENT.md
- [ ] No fixed-interval timer against a metered service

## 3. Testing

- [ ] Unit tests for business logic, inside `{{VERIFY_CMD}}`
- [ ] Error scenarios: missing data, permission denied, network failure
- [ ] Verified on the real build (TESTING_GUIDE.md), not only in dev
- [ ] `needs:manual-check` on the issue if acceptance needs a person watching the real build
- [ ] Smoke check updated if this adds a flow where a regression costs money or data

## 4. Documentation

- [ ] Every doc this feature made wrong is rewritten (CLAUDE.md → Required doc action per change)
- [ ] `documentation.md` updated if a doc was added, renamed or removed
- [ ] `CLAUDE.md` updated if agents must read a new doc before working here
- [ ] Unresolved items opened as issues; the feature issue closed by the final commit (`Closes #n`)

## 5. Code quality

- [ ] `{{VERIFY_CMD}}` passes
- [ ] No debugging code, no secrets
- [ ] Comments explain non-obvious *why*, cite ENG/ADR where a decision drives the code

**A feature is not done until its docs are updated and its issue is closed.**
