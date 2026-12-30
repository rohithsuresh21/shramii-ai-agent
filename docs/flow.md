# Agent and response flow

This implementation refines [the original agent diagram and integration sketch](design-evolution.md). The orange calling, detail and decision stages remain in their original order; the annotations expose state, validation, slot transactions and the response envelope.

![Annotated original agent design](assets/refined-original-design.svg)


```mermaid
flowchart TD
  A[Booking platform / text simulator] --> B[Calling agent]
  B -->|1 or 3| C[Collect details]
  C --> D[Detail agent]
  B -->|2| E[Decision agent]
  B -->|Invalid or no answer| R[Retry / callback log]
  B -->|Opt-out check| O[Suppress call if opted out]
  D --> L[LangChain + shared LLM]
  L --> J[Validated extraction JSON]
  J --> Q{Intent and required fields}
  Q -->|Missing / vague| C
  Q -->|FAQ question| F[Retrieve verified FAQ / price list]
  F -->|Grounded answer| V[Response output]
  F -->|No evidence| H[Human handoff]
  Q -->|Urgent / unclear| H
  Q -->|Valid request| E
  E --> S[Deterministic scheduler / SQL transaction]
  S -->|Full| C
  S -->|Committed result| V
  H --> V
  R --> V
  V --> T[response_text + language]
  T --> U[Text or optional browser TTS]
  U --> A
  S --> P[(PostgreSQL)]
  V --> M[(MongoDB audit)]
  G[LangGraph shared state] -.-> B
  G -.-> D
  G -.-> E
  X[LangSmith traces] -.-> G
```

The graph invokes one customer turn at a time and returns updated state to the simulator; the simulator resubmits it on the next turn. LLM output is Pydantic-validated extraction JSON; critical customer-facing booking success text is generated only from the verified execution result. The final output contains `response_text`, status, reason, alternatives, and escalation flag. Only response_text enters TTS.
