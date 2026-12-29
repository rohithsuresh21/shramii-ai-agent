# Local verification results

Environment: Python 3.12; mock extractor; in-memory reference storage; real LangGraph execution.

Latest local test run: **24 passed, 1 skipped** (live database test requires services).

| Scenario | Observed status | Reason |
|---|---|---|
| invalid key | invalid_key | Invalid DTMF key; retry. |
| no answer | callback | No answer; retain booking and queue callback. |
| changed confirmation | cancelled | Explicit cancellation released the reserved slot. Freed slot assigned to W001 by waiting-list priority. |
| vague time | clarify_slot | Time preference is ambiguous. |
| slot full | full | All technicians are occupied at the requested time. |
| urgent hazard | escalated | Urgent appliance safety issue. |
| unknown cost | escalated | FAQ has no verified answer. |
| do not call | opted_out | Do-not-call flag saved. |
| confirmed visit | confirmed | Original slot confirmed. |
| rescheduled visit | rescheduled | Available slot verified and reserved. Freed slot assigned to W001 by waiting-list priority. |
| known FAQ | faq_answer | Retrieved FAQ source: visit_fee. |
| model timeout injection | escalated | Extraction failed (TimeoutError). |

All eight mandatory scenarios were asserted by pytest. Additional checks cover concurrent slot allocation, waiting-list eligibility, Hindi/English FAQ and extraction, JSONL schema validation, bounded retries, model and DB failure, audit failure, environment configuration, and Streamlit startup/conversation.

The earlier full GitHub Actions run [#13](https://github.com/rohithsuresh21/shramii-ai-agent/actions/runs/52594775798) passed the live PostgreSQL/MongoDB integration test. This local result covers the current code; the new CI revision verifies the updated suite. Cloud model responses, audible browser playback and LangSmith cloud traces are not claimed by these results.
