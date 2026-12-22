# Engineering lessons

Lessons learned the hard way, true for any project. Each one has the rule, the incident that
taught it, and what to do on day one of the next project. The kit's templates and setup skill
turn the day-one lists into files and checks, so a new project starts with them.

Most came from building SiteKit, a mobile field app for trade contractors (React Native,
Express, Postgres on Neon, self-hosted on Coolify), with AI coding agents doing much of the
typing. Numbers are allocation order. New lessons are added with the `record-lesson` skill.

| # | Lesson |
|---|---|
| [L-001](#l-001-set-up-visibility-and-spending-caps-on-day-one) | Set up visibility and spending caps on day one |
| [L-002](#l-002-every-change-to-a-server-is-written-down-or-its-lost) | Every change to a server is written down, or it's lost |
| [L-003](#l-003-settings-in-a-hosts-dashboard-are-hidden-code) | Settings in a host's dashboard are hidden code |
| [L-004](#l-004-know-exactly-which-build-is-running-where) | Know exactly which build is running where |
| [L-005](#l-005-test-the-thing-you-ship-not-something-next-to-it) | Test the thing you ship, not something next to it |
| [L-006](#l-006-generated-files-go-stale-without-telling-you) | Generated files go stale without telling you |
| [L-007](#l-007-status-documents-rot-decision-documents-dont) | Status documents rot; decision documents don't |
| [L-008](#l-008-apps-on-phones-update-slowly-servers-update-in-minutes) | Apps on phones update slowly; servers update in minutes |
| [L-009](#l-009-secrets-never-go-in-the-client) | Secrets never go in the client |
| [L-010](#l-010-agent-rules-are-requests-hooks-enforce-them) | Agent rules are requests; hooks enforce them |

---

## L-001: Set up visibility and spending caps on day one

**Applies to:** anything deployed, hobby projects included.

**The rule**

- **"Running" is not "working".** A host's dashboard showing a container as up says nothing
  about whether users can reach it. Watch the thing users hit, from outside the server.
- **Alerts go where you'll see them**: your phone, not an inbox you check weekly.
- **Every pay-per-use service gets a cap or usage alert** before it gets real traffic:
  databases, AI APIs, maps, email. A bug should hit a limit, not your card.
- **Never poll a service that bills while awake.** A timer that runs every minute keeps a
  serverless database on all month. Wake background work when there's work, or when it's due.
- **Fail loudly, then recover by yourself.** When something can't start, retry with
  exponential backoff and a cap. Never crash-loop, and never sit quietly looking healthy.

**What happened.** The API was down for over a week and nobody noticed for four days. A
once-a-minute background check kept the serverless database awake, so the free plan's
monthly compute ran out. The database refused every connection and the container restarted
5,588 times. The host showed it as running the whole time. Monitoring had been parked as a
"for later" problem.

**Day one**

- [ ] A `/health` endpoint that checks its dependencies without keeping them awake
- [ ] An outside uptime monitor on it, alerting to your phone
- [ ] Host alerts on container restarts and failed deploys
- [ ] Caps or usage alerts on every paid API and database
- [ ] No fixed-interval timers against metered services
- [ ] Startup retries with backoff, never an instant crash-loop
- [ ] A written list of where each alert goes, what it covers, and what it doesn't

## L-002: Every change to a server is written down, or it's lost

**Applies to:** any server you manage yourself.

**The rule**

- **Write down every infrastructure change when you make it**: ports, users, keys,
  firewall rules, anything changed by hand.
- **Keep a tested way back in** that doesn't depend on the thing you're changing: a second
  SSH key, the provider's web console, recovery codes.
- **Prefer config that lives in the repo** over settings changed by hand on the server.

**What happened.** The SSH port and root-login settings were changed and never recorded,
and the deploy tool's own SSH key got corrupted. SSH and dashboard access were lost in the
same session, and the only fix was to wipe the server and rebuild it.

**Day one**

- [ ] A deployment doc that records every manual change, updated when the change is made
- [ ] A second way into the server, tested once

## L-003: Settings in a host's dashboard are hidden code

**Applies to:** any platform host (Coolify, Render, Vercel, Heroku-style).

**The rule**

- **One way to build and run, defined in the repo** (a Dockerfile or config file), the
  same on every host.
- **Leave the dashboard's build and start command fields empty.** A value there silently
  replaces the repo's.

**What happened.** A start command typed into the host's dashboard replaced the real one
and dropped the migration step. No deploy ran a migration for weeks. The API ran new route
code against an old schema, and every sign-in failed with "provisioning failed". It looked
like an auth bug and took an evening to trace.

**Day one**

- [ ] Build and start defined in a repo file; dashboard command fields empty
- [ ] After a deploy that adds a migration, check that the schema actually changed

## L-004: Know exactly which build is running where

**Applies to:** anything with more than one place code runs.

**The rule**

- **Everything deployed reports its version.** The server's `/health` returns its commit;
  an app shows its build.
- **Step one of debugging is checking what's actually running**, before reading any code.

**What happened.** A day was lost because the phone was still running an old preview build,
and the new code never reached it. Weeks later, during an outage, both the phone and the
server turned out to be on builds nobody expected.

**Day one**

- [ ] `/health` (or equivalent) returns the deployed commit
- [ ] The app shows its build or commit somewhere you can find it

## L-005: Test the thing you ship, not something next to it

**Applies to:** every build.

**The rule**

- **The check must run on the artifact you deploy.** A passing type check or a local dev
  server proves nothing about the Docker image or the release build.

**What happened.** The type check passed but the server wouldn't start: a shared workspace
package shipped raw TypeScript and had to run through a loader the production start command
didn't use. Only building and running the real image showed it.

**Day one**

- [ ] CI or a pre-push step builds the real deploy artifact
- [ ] Before handing a build to anyone, run it the way they will

## L-006: Generated files go stale without telling you

**Applies to:** any generated code or native project (Expo prebuild, codegen, lockfiles).

**The rule**

- **Regenerate whenever the inputs change**, or don't commit the generated output at all.

**What happened.** The generated Android project hadn't been regenerated in three months.
Release builds had no push-notification config, so notifications silently never worked.
Nothing errored.

**Day one**

- [ ] Write down which folders are generated, from what, and the command that regenerates them
- [ ] Regenerate before every release build when config or plugins changed

## L-007: Status documents rot; decision documents don't

**Applies to:** every project's documentation.

**The rule**

- **Docs explain why. The issue tracker holds what's left.** No to-do lists, roadmaps or
  status pages in markdown.
- **Decisions get recorded the day they're made**, with their reasoning.

**What happened.** A markdown roadmap listed a schema that had already shipped as unstarted
work, and marked as done an endpoint that never existed. Agents built from it. Three status
documents were archived, and status moved to GitHub Issues.

**Day one**

- [ ] An issue tracker for status; a decision log for the why
- [ ] No status, checklist or roadmap markdown files

## L-008: Apps on phones update slowly; servers update in minutes

**Applies to:** any project with a mobile app, CLI or SDK talking to your own server.

**The rule**

- **API changes only add.** Never rename or remove a field: old builds keep running for months.
- **Deploy the server before the client that needs it.**
- **The client checks that the server's version is new enough**, and says so, instead of
  failing strangely.

**What happened.** Mobile releases take days to reach phones and some users never update,
while the API deploys in minutes. Treating them as one release breaks whichever one lags.

**Day one**

- [ ] An API contract version, returned by `/health` and checked by the client
- [ ] A written rule: additive-only responses

## L-009: Secrets never go in the client

**Applies to:** every app and website.

**The rule**

- **Every paid or privileged API call goes through your server**, which holds the key,
  enforces limits and keeps logs.
- **Anything shipped to a phone or browser is public.** An app binary can be unpacked and
  its keys read.

**What happened.** The app used to hold an AI provider's API key. Anyone who unpacked the
build could have run up the bill. Transcription and parsing moved behind the API.

**Day one**

- [ ] No secret in any client bundle or public env prefix (`EXPO_PUBLIC_*`, `VITE_*`, `NEXT_PUBLIC_*`)
- [ ] Paid APIs called only from the server, behind auth and rate limits

## L-010: Agent rules are requests; hooks enforce them

**Applies to:** every project that uses AI coding agents.

**The rule**

- **Instructions are soft.** `CLAUDE.md` and `AGENTS.md` are read by the model, which
  chooses to follow them. Anything that must not happen needs a layer the *tool* enforces.
- **Each agent has its own config, and none reads another's.**

  | Layer | Claude Code | Codex |
  |---|---|---|
  | Instructions | `CLAUDE.md` (+ `@imports`) | `AGENTS.md`, joined from repo root down |
  | Permissions | `.claude/settings.json` allow / ask / deny | `~/.codex/config.toml` (home, not repo): sandbox + approval policy |
  | Command rules | same settings file | `.codex/rules/*.rules` |
  | Hooks | `PreToolUse` in settings or a plugin | `.codex/hooks.json` `PreToolUse` (can block, can't ask) |

- **Use hooks.** A pre-tool-use hook sees every file edit *and* every shell command, which
  per-path permission rules miss (`sed -i`, `>`, scripts).
- **Guardrails fail closed.** Both agents can run the action anyway if a hook crashes, so the
  hook must refuse on any error. A script can't refuse if it never starts (missing file or
  Python), so end the hook command in `|| exit 2`. Keep it where the agent can't edit it.
- **A guardrail isn't a boundary.** A hook that reads command text stops ordinary mistakes,
  not an agent working around it (a path in a variable, a script written then run). Put the
  real check where the agent can't reach: a person approving protected-file diffs at merge.
- **Test the guardrail like code.** Feed it sample inputs and check that a protected edit is
  actually refused. The first version crashed on the Mac's system Python, which would have
  failed open.
- **Uncommitted instruction files are already in force.** Agents load them from disk.
  Check `git status` on them before starting work.
- **The secondary agent gets the same or stricter limits** as the primary one, never looser.

**What happened.** `AGENTS.md` had a section another agent had most likely added, and
`CLAUDE.md` had an import from an earlier session. Both were uncommitted, and both had been
steering agents for up to two weeks. The second agent's only protection was the written
rule: its sandbox let it write any repo file without asking.

**Day one**

- [ ] Instruction files with the rules, protected from agent edits
- [ ] Per-agent enforcement: Claude permission rules + hook, Codex hook + rules
- [ ] One shared guard script for both agents, failing closed, kept where agents can't write
- [ ] Destructive commands (`--force`, `reset --hard`, `rm -rf`, direct merges) gated for every agent
- [ ] Agent config folders committed, so changes show in diffs
- [ ] Tested: ask each agent to edit a protected file and watch it refused
- [ ] Merges that change protected files need a person, not just a green check
- [ ] CI: read-only `GITHUB_TOKEN` by default, actions pinned to commit SHAs
