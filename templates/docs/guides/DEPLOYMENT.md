# Deployment and operations

Where {{PROJECT}} runs, how it gets there, and how we find out when it breaks. This file
states what is true today; open work lives in issues. Fill each table in on day one, before
there are users (LESSONS L-001 to L-004).

## Where it runs

| Piece | Host | Built from | Deployed by | Health |
|---|---|---|---|---|
| <!-- API --> | | <!-- api/Dockerfile --> | <!-- push to main --> | <!-- https://…/health --> |

**Build and start are defined in the repo**, never in a host's dashboard. Leave the
dashboard's build and start command fields empty: a value there silently replaces the repo's.

**Every deployed piece reports what it is.** `/health` returns the commit (and the API
contract version, if clients depend on it). Step one of any debugging is checking what's
actually running.

## Health

`/health` checks its dependencies **without keeping them awake**: a metered database is only
checked while the service is already in use. A dependency that is down makes `/health` fail,
so the monitor sees it.

## Monitoring: who finds out, and how

"Running" is not "working". A dashboard showing the container as up says nothing about
whether users can reach it.

| What | Watched by | Alerts to | Doesn't cover |
|---|---|---|---|
| <!-- /health from outside --> | <!-- uptime monitor --> | <!-- Slack on phone --> | <!-- slow responses --> |
| <!-- container restarts, failed deploys --> | <!-- host --> | | |

Alerts go where someone sees them within the hour, which means a phone, not a weekly inbox.

## Spending caps

Every pay-per-use service has a hard cap or usage alert **before** it gets traffic. A bug
should hit a limit, not a card.

| Service | Billed on | Cap / alert | Where it's set |
|---|---|---|---|
| | | | |

**Nothing polls a metered service on a fixed timer.** Background work wakes when it's due.

## Startup and failure

When something can't start, it retries with exponential backoff and a cap. It never
crash-loops, and never sits quietly looking healthy.

## Secrets

Where each secret lives, **never its value**:

| Secret | Used by | Stored in | Rotated |
|---|---|---|---|
| | | | |

No secret goes in a client bundle or a public env prefix (`VITE_*`, `NEXT_PUBLIC_*`,
`EXPO_PUBLIC_*`).

## Access

A second, tested way into every server that doesn't depend on the thing you're changing
(a second key, the provider's console, recovery codes).

| Server | Primary access | Fallback | Last tested |
|---|---|---|---|
| | | | |

## Changes made by hand

Every change made on a server or in a dashboard, recorded **when it's made**: ports, users,
keys, firewall rules, DNS, env vars. Anything not written here will be lost in a rebuild.

| Date | Where | Change | Why |
|---|---|---|---|

## Gotchas

<!-- Each deploy or platform quirk that bit once, with the symptom that identifies it. -->
