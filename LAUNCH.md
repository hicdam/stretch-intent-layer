# Stretch Intent Layer — Render launch

## 1. GitHub
Create a repository named `stretch-intent-layer`, put the contents of this directory at the repository root, commit, and push. `render.yaml` must remain at the repo root.

## 2. Render Blueprint
In Render: **New > Blueprint**, connect the GitHub repository, choose the production branch, and apply the Blueprint. Render will create:

- `stretch-intent-layer` web service
- `stretch-intent-db` PostgreSQL
- `stretch-intent-rate-limit` Key Value

When prompted, set `OPENAI_API_KEY`.

## 3. Smoke test
Open the generated `*.onrender.com` service URL and check:

- `/api/health` returns healthy
- home page loads
- one low-risk interpretation completes
- one consequential request is classified conservatively
- feedback submission works
- no raw text is persisted when contribution is unticked

## 4. Domain
In the Render web service: **Settings > Custom Domains > Add Custom Domain**. Recommended: `intent.thisisstretch.com`. Add the CNAME record requested by Render at the DNS provider, then verify in Render. Render handles TLS.

## 5. Public launch gates
Before broadcasting the URL:

- confirm API spend/rate limits
- confirm privacy copy and retention policy
- test quota enforcement
- test mobile layouts
- test 429/5xx provider failures
- configure error monitoring
- create a rollback release/tag
