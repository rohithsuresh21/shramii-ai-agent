# Local verification results

Environment: Python 3.12; mock extractor; in-memory reference storage; real LangGraph execution.

Latest local test run: **23 passed, 1 skipped** (live database test requires services).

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

All eight mandatory scenarios were asserted by pytest. Additional checks cover concurrent slot allocation, waiting-list eligibility, Hindi/English FAQ and extraction, JSONL schema validation, bounded retries, model and DB failure, audit failure, and Streamlit startup/conversation.

Cloud model responses, browser audio playback, LangSmith cloud traces, and live database verification are not claimed by these results. The optional integration test and CI service configuration are included.
