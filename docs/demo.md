# Three-minute recording checklist

This is a recording plan, not a claim that a video or cloud traces have already been created.

| Time | Show live |
|---|---|
| 0:00–0:25 | Flow diagram: three agents, shared state, LLM/RAG, PostgreSQL/MongoDB |
| 0:25–1:00 | Streamlit: confirm, enter problem/landmark/exact slot; show JSON and schedule |
| 1:00–1:25 | Cancel another booking; show freed slot assigned to W001 |
| 1:25–1:55 | Wrong key, full time, burning smell and unknown repair cost; show handoff |
| 1:55–2:20 | Database queries: tomorrow's schedule and Mongo handoff document |
| 2:20–2:45 | Run pytest; show 8 required cases, JSONL examples |
| 2:45–3:00 | Show successful and failed LangSmith traces; integration design |

## LangSmith

Set LANGSMITH_TRACING=true, LANGSMITH_API_KEY and LANGSMITH_PROJECT in .env, then run `python -m shramii.demo`. The successful confirmation appears under customer_turn. For a genuine failure trace, inspect simulated_model_timeout (deliberately raises TimeoutError); its parent customer turn recovers via human handoff. Share links from your own LangSmith project, not example IDs.

## Database demo

```sql
SELECT * FROM final_schedule
WHERE visit_date = (now() AT TIME ZONE 'Asia/Kolkata')::date + 1
ORDER BY technician_id, slot;
```

```javascript
db.call_audit.findOne({"outcome.human_handoff": true})
db.call_audit.find({"outcome.human_handoff": true}, {_id:0, booking_id:1, transcript:1, outcome:1})
```

Use database mode for the actual demo. Voice output is optional and relies on an installed browser voice; it is not a real telephone call.
