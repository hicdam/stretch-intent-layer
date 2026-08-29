# Production architecture

```
Browser / future Mac overlay
        |
        v
Stretch Intent API (stateless Flask/Gunicorn container)
        |
        +--> Intent Compiler provider boundary --> OpenAI now / other models later
        |
        +--> Postgres: anonymous run metadata, opt-in corpus, feedback
        |
        +--> Render Key Value (Redis-compatible): distributed quota + abuse policy
```

## Scale principles

- Stateless web instances; horizontal scale is safe.
- Postgres is canonical state. No SQLite in production.
- Raw text is not retained unless the user opts into the research corpus.
- Inputs are hashed for de-duplication/metrics without retaining private text.
- Model output is schema-constrained.
- Compiler version is stored on every run so benchmark regressions can be attributed.
- Model/provider is configuration, not product architecture.
- Cost is controlled by daily anonymous quotas and input-size limits.

## Next scale boundary

Rate limiting is already distributed through Render Key Value; when traffic justifies it, add edge-level WAF/rate limiting, add a job queue for benchmark runs, and separate the public compiler API from research workers. No user-facing rewrite is required.
