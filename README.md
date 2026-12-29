# Shramii Voice AI Agent

A mock service-booking assistant for 10 visits, 3 technicians and 4 waitlisted customers. It uses a LangGraph workflow, LangChain model calls/structured extraction, grounded FAQ retrieval, transactional PostgreSQL scheduling and MongoDB audit documents.

## Quick start (Python 3.12)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m shramii.demo
python -m pytest -q
streamlit run app.py
```

Default mode is a deterministic text simulation with in-memory stores, explicitly intended for repeatable tests. It is not an LLM or a live database. To exercise the actual integration, start PostgreSQL and MongoDB with `docker compose up -d`, set `STORAGE=database` in .env, and run `python -m shramii.seed`. To reset the mock scenario, run the same seed module with `--reset` (deletes only this demo's records). Do not connect to production databases.

For real model extraction set `MODEL_PROVIDER=gemini`, `GOOGLE_API_KEY` and `MODEL_NAME` to a model supporting structured output; alternatively set `MODEL_PROVIDER=ollama` and `MODEL_NAME=qwen3.5:2b` after starting Ollama locally. Text simulation is the default; no actual calls occur. The LLM extracts intent/data and receives retrieved FAQ context, never directly changes bookings. FAQ replies are checked against the approved source before being spoken. Verified database results drive confirmation messages. FAQ prices are explicitly fictional.

For LangSmith set `LANGSMITH_TRACING=true`, `LANGSMITH_API_KEY` and `LANGSMITH_PROJECT=shramii-assignment` before running the demo. Open the project and copy the run links (one successful and one failure/retry). The seeded data is mock only. No API secrets belong in Git.

## Data ownership

PostgreSQL stores normalized customers, technicians, visits, waiting list, call responses and final schedule. A partial unique index protects active technician slots; a transaction and advisory lock serialize allocation/reallocation. MongoDB stores append-only conversation transcripts, extracted JSON and decision logs; these share booking and event IDs with SQL. See `sql/schema.sql`, `sql/queries.sql`, and `docs/integration.md`.

The audit write is separate from the SQL transaction: an audit failure is surfaced and must be reconciled, not interpreted as a failed booking. For real deployment use a durable transactional outbox and idempotent webhook processing (see integration design).

## Deliverables

- `docs/flow.md`: graph and voice-output flow
- `docs/integration.md`: one-page integration proposal
- `data/training.jsonl`: ten bilingual extraction examples (no training required)
- `tests/`: eight required cases and scheduling invariants
- `docs/demo.md`: demo recording checklist and trace instructions
- `docs/test-results.md`: observed results from the latest local run
- `.github/workflows/tests.yml`: CI with disposable database services

Never use real customer data or phone numbers. For the assignment, text simulation is sufficient.
