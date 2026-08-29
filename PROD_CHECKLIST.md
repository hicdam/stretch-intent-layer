# Production launch checklist

## Required before public link
- [ ] Create Render Postgres database and web service (Blueprint included).
- [ ] Add OPENAI_API_KEY in Render secrets.
- [ ] Confirm chosen OPENAI_MODEL is enabled for the account.
- [ ] Replace draft privacy page with reviewed Stretch privacy notice and retention period.
- [ ] Add Stretch legal entity/contact/controller details.
- [ ] Put custom domain behind HTTPS, e.g. `intent.thisisstretch.com`.
- [ ] Add Cloudflare or Render-level abuse controls if public traffic grows.
- [ ] Set a monthly OpenAI project spend cap/alerts appropriate to the giveaway budget.
- [ ] Smoke-test privacy: unchecked contribution must persist `raw_text = NULL`.
- [ ] Smoke-test quota and 429 behaviour.
- [ ] Smoke-test provider outage: no raw text should be persisted on failed compile.
- [ ] Run benchmark regression suite before changing compiler version.

## Strongly recommended after alpha
- [ ] Redis/edge token-bucket limiter.
- [ ] Admin-only metrics dashboard with no raw private text.
- [ ] Separate benchmark worker service.
- [ ] Provider gateway with at least two model vendors.
- [ ] Data deletion endpoint/process for opted-in examples.
- [ ] CSP nonce instead of inline-style allowance.
