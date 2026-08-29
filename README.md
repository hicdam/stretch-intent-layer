# Stretch Intent Layer — production alpha

A free, shareable Stretch utility that turns rough human expression into inspectable, executable intent for AI.

## What is production-hardened in this package

- Postgres-ready, stateless web service
- Docker + Render Blueprint
- strict structured model output
- multidimensional confidence
- ambiguity classification
- goal stack + negative intent + success conditions
- competing interpretation hypotheses + adversarial check
- explicit authority boundary
- anonymous browser session
- distributed per-session and per-network free quotas via Render Key Value, with DB fallback
- raw input **not stored by default**
- explicit opt-in research corpus
- versioned compiler + model/token/latency telemetry
- feedback labels: exactly / close / wrong / overreached
- security headers and request-size limits
- deterministic local fallback for development only

## Local run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Open `http://127.0.0.1:8765`. With no API key, local fallback is used only when `ALLOW_LOCAL_FALLBACK=true`.

## Render deployment

1. Push this directory to a GitHub repository.
2. In Render choose **New > Blueprint** and select the repo.
3. Render reads `render.yaml` and creates the web service + Postgres database.
4. Add `OPENAI_API_KEY` when prompted.
5. Confirm the configured `OPENAI_MODEL` exists in your OpenAI project.
6. Deploy and test `/api/health`.
7. Add a custom domain such as `intent.thisisstretch.com`.

## Data behaviour

Unchecked contribution: the database stores operational metadata, hashes, compiler/model version, latency/tokens and quota records; `raw_text` and `result_json` remain NULL.

Checked contribution: raw input and structured result are retained anonymously for the Intent Corpus.

Before a real public launch, have the privacy notice and retention/deletion process reviewed.

## OpenAI integration

The compiler uses the Responses API with JSON Schema Structured Outputs and `store=False`. Provider/model selection is isolated in `compiler.py`, so a second provider can be introduced without changing the public API.
