# Booking platform integration — proposed, not implemented

The original integration diagram is the design evidence for this proposal. It is preserved unmodified below; the [annotated refinement](design-evolution.md) shows how the original layout maps to the running prototype and proposed platform boundaries.

[![Original integration design by Rohith M S](assets/original-integration.webp)](assets/original-integration.webp)

![Annotated refinement of the original architecture](assets/refined-original-design.svg)


```mermaid
flowchart LR
  P[Existing booking platform] -->|Signed event / booking ID| A[API gateway]
  A --> Q[Durable inbound event queue]
  Q --> G[LangGraph call session]
  G --> L[LangChain LLM / FAQ]
  G --> S[Slot transaction]
  S --> DB[(PostgreSQL)]
  S --> OB[Transactional outbox]
  OB --> M[(MongoDB audit)]
  OB --> W[Signed result webhook]
  W --> P
  G --> H[Human review queue]
  G --> T[Telephony / STT / TTS adapter]
  T --> G
```

| Proposed interface | Contract |
|---|---|
| POST /calls | booking_id, idempotency_key; returns call_id and 202 |
| POST /calls/{call_id}/events | event_id, DTMF or text, timestamp; signed callback |
| GET /schedule?date=... | technician, slot, booking, status |
| POST /handoffs/{id}/resolve | authorized operator decision and reason |
| booking.updated webhook | event_id, booking_id, status, slot, reason; retry until acknowledged |

**Data:** PostgreSQL customers, technicians, visits, waiting_list, call_responses and final_schedule view; partial unique indexes enforce slot and active customer uniqueness. MongoDB call_audit holds transcript, extraction and decision with event_id/booking_id. Production additions: durable sessions, consent/opt-out, outbox, callback jobs and idempotency-key uniqueness. No real calls or external booking platform integration in this prototype.

**Failure handling:** Verify webhook signatures and timestamps; deduplicate IDs before mutation; use retry/backoff and dead-letter queue for transient failures; preserve reservations until explicit cancellation or confirmed rescheduling. Transaction rollback leaves original schedule intact. Publish committed outcomes through an outbox; reconcile audit failures; route urgency, unsupported FAQ and repeated failures to a person. Store no credentials or raw customer PII in traces. Authenticate operator actions and redact transcripts.
