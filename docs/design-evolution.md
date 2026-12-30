# Design evolution — Rohith M S

The diagrams below preserve the original hand-designed Excalidraw workflow supplied for this assignment. They are design evidence, not screenshots fabricated after implementation. The annotated version is a refinement of the same composition rather than a replacement architecture.

## Original integration sketch (unaltered)

[Open the full original export](assets/original-integration.webp)

![Original integration design by Rohith M S](assets/original-integration.webp)

## Earlier agent design (unaltered)

[Open the full earlier export](assets/original-agent-design.webp)

![Original agent workflow iteration](assets/original-agent-design.webp)

## Annotated refinement

![Refined integration diagram retaining the original design layout](assets/refined-original-design.svg)

The input path remains on the left, the three agents retain their orange identity and vertical ordering, data persistence stays on the left, retrieval and scheduling checks remain on the right, and final output remains below the decision stage. The new annotation makes implementation details explicit. It is not an exact transcription of the small handwritten labels.

| Original design element | Refinement in the implementation |
|---|---|
| Calling agent and customer input | DTMF, free-text input, retry dispositions and persisted do-not-call flag |
| Detail agent | LangChain adapter, Pydantic extraction JSON, FAQ retrieval and conditional clarification |
| Decision agent | Deterministic scheduler with capacity checks, waitlist allocation and rollback |
| Data split | PostgreSQL for authoritative bookings; MongoDB for turn audit |
| Error / output branches | Explicit human handoff, verified outcome schema and optional speech adapter |
| Integration boundary | Signed webhooks, durable queue and outbox are proposed, not deployed |
| Observability | LangSmith successful and failed trace evidence |

The default running implementation is a text simulator. The integration drawing is a design for connecting it to an existing booking platform, not a claim of deployed telephony or webhooks. See [flow](flow.md), [integration](integration.md), [test results](test-results.md) and [trace evidence](traces.md).
