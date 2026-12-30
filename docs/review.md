# Technical review guide

## Suggested 20-minute walkthrough

| Time | Topic | Evidence |
| --- | --- | --- |
| 0–3 min | Problem, fixtures and boundaries | [Flow](flow.md), README architecture |
| 3–7 min | Calling, detail, and decision agents | `graph.py`, `state.py`, typed contracts |
| 7–11 min | Successful booking and waitlist allocation | Run `python -m shramii.demo`; inspect schedule |
| 11–14 min | Failure handling and retrieval | Eight required scenarios, FAQ sources, timeout |
| 14–17 min | Persistence and concurrency | PostgreSQL schema, MongoDB audit, integration test |
| 17–20 min | Observability, design trade-offs and next steps | [Traces](traces.md), [integration](integration.md) |

## Questions to be ready to answer

- **Why LangGraph?** The workflow has conditional state transitions and human handoff. A single prompt cannot enforce booking constraints or reliably distinguish clarification from execution.
- **Why structured output?** The extraction contract converts language into validated fields; the deterministic decision engine controls side effects. A valid extraction is not proof a slot is available.
- **Why two databases?** Reservation capacity and relational constraints belong in PostgreSQL; flexible per-turn transcripts and decision logs belong in MongoDB. Their writes are not an atomic distributed transaction.
- **Why a partial unique index?** It rejects two active visits for the same technician/date/slot while retaining cancelled history. A transaction-scoped advisory lock serializes the allocation planner.
- **What happens if a reschedule is impossible?** The old reservation stays intact and valid alternatives are returned.
- **What is RAG here?** A small closed bilingual approved FAQ with deterministic phrase retrieval; exact validated source text is the fallback. It purposefully declines answers outside its evidence.
- **What happens on failure?** An extraction timeout or unresolved/urgent request routes to human review. A separate audit-write failure is surfaced rather than misreporting an already committed booking.
- **How does voice work?** The UI's optional browser speech adapter reads the verified `response_text`; the system is a text simulation, not a live telephony integration.
- **What does the test evidence prove?** Local tests and the displayed traces use mock extraction. The database test exercises disposable PostgreSQL and MongoDB. The live-model smoke workflow is separate and must pass before claiming successful inference.

## Local live-model smoke run (Windows PowerShell)

With Ollama installed and the local model available:

```powershell
ollama list
$env:MODEL_PROVIDER = "ollama"
$env:MODEL_NAME = "qwen3.5:2b"
$env:STORAGE = "memory"
$env:LANGSMITH_TRACING = "false"
python -m shramii.demo
```

Check the actual output and errors, particularly the successful exact-slot reschedule. Do not confuse a controlled escalation with successful inference. The optional GitHub Actions live-model smoke test asserts validated extraction and a successful booking.

## Remaining production concerns

Real telephony consent and retries, session checkpointing, richer multilingual evaluation, durable transactional outbox, webhook authentication and idempotency, and operator tooling. The integration diagram is a proposal, not deployed infrastructure.
