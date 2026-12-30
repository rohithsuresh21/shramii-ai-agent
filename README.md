<p align="center">
  <img src="docs/assets/readme-hero.png" alt="Shramii — every conversation, one verified outcome" width="100%">
</p>

<p align="center">
  <a href="https://github.com/rohithsuresh21/shramii-ai-agent/actions/workflows/tests.yml"><img alt="Build and integration tests" src="https://github.com/rohithsuresh21/shramii-ai-agent/actions/workflows/tests.yml/badge.svg"></a>
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-172C38?style=flat-square&logo=python&logoColor=white">
  <img alt="LangGraph" src="https://img.shields.io/badge/Orchestration-LangGraph-147D6C?style=flat-square">
  <img alt="PostgreSQL 16" src="https://img.shields.io/badge/PostgreSQL-16-336791?style=flat-square&logo=postgresql&logoColor=white">
  <img alt="MongoDB 7" src="https://img.shields.io/badge/MongoDB-7-147D6C?style=flat-square&logo=mongodb&logoColor=white">
</p>

<p align="center">
  <a href="#see-it-work">See it work</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#inside-the-system">Internals</a> ·
  <a href="#installation">Installation</a> ·
  <a href="#verification">Verification</a> ·
  <a href="#contributing">Contributing</a>
</p>

# A conversational service desk, backed by real booking logic

**Shramii** is a multi-agent prototype for appliance-repair operations. It takes a customer's confirmation, cancellation, rescheduling request or service question, interprets the request in English or Hindi, and executes the next appropriate operation against the schedule.

The central engineering constraint is simple: **a language model can interpret a request, but only the execution layer can confirm a booking.**

A customer who asks for an occupied slot should be offered another time, not get a fabricated confirmation. A cancelled booking should release its reservation and make that capacity available to a suitable waiting customer. An unsupported price query or urgent safety issue should reach human review. These are explicit graph transitions and database operations, rather than informal instructions given to a chatbot.

<table align="center">
  <tr>
    <td align="center"><strong>10</strong><br><sub>Initial repair visits</sub></td>
    <td align="center"><strong>3</strong><br><sub>Technicians</sub></td>
    <td align="center"><strong>4</strong><br><sub>Waitlisted customers</sub></td>
    <td align="center"><strong>2</strong><br><sub>Supported languages</sub></td>
  </tr>
</table>

> The repository runs entirely with fictional data and a local text simulator by default. Real model providers and databases are configurable. It does not make live telephone calls.

## See it work

Consider booking `B001`. It is originally reserved with technician `T01` at 09:00. The customer asks to move the visit to 14:00. Shramii finds an available technician, moves the visit, releases the original reservation and allocates that freed slot to the first eligible waitlisted customer.

<img src="docs/assets/readme-scenario.png" alt="Actual mock-mode execution: B001 moves from T01 at 09:00 to T03 at 14:00; W001 receives T01 at 09:00." width="100%">

*Figure: before and after schedule, rendered from an actual mock-mode execution. The illustration is not a screenshot or fabricated production metric.*

The entire sequence can be reproduced from a clean fixture:

```python
from shramii.config import Settings
from shramii.factory import create_system

system = create_system(Settings(provider="mock", storage="memory"))
state, prompt = system.start("B001")

state = system.turn(state, "3")
state = system.turn(state, "problem: not cooling; landmark: school; 2 PM")

print(state["outcome"].response_text)
# Your visit has been moved to 14:00.
```

The output is backed by the scheduler's actual result, not a response guessed by the language model. The same execution contract is used when the memory implementation is replaced with PostgreSQL.

[Run the application](#installation) · [Read the demo walkthrough](docs/demo.md)

---

## What the system handles

| Capability | Implementation |
| --- | --- |
| Call interaction | DTMF-style confirmation, cancellation, rescheduling and no-answer handling |
| Multilingual conversation | English and Hindi extraction, follow-up questions and localized responses |
| Typed outputs | Pydantic validation for language-model data and operational outcomes |
| Grounded questions | Closed FAQ retrieval, approved answer matching and human fallback |
| Schedule reconciliation | Deterministic slot selection, failed-reschedule preservation and waitlist allocation |
| Data persistence | Relational bookings in PostgreSQL; transcript and decision audit in MongoDB |
| Customer preferences | Persistent do-not-call flag checked before new simulated calls |
| Observability | Optional LangSmith traces, outcome reasons and surfaced audit failures |
| Voice response | Browser text-to-speech for the verified reply, when a supported voice is available |

## Architecture

<img src="docs/assets/refined-original-design.svg" alt="Annotated refinement of Rohith's original agent and integration design" width="100%">

**Design provenance:** This implementation follows the original hand-designed Excalidraw workflow. The three orange agents, input routing, data split, retrieval and scheduler checks, and output branch are retained. See the [design evolution and original exports](docs/design-evolution.md).

<details>
<summary>View the original integration design (unaltered)</summary>

<img src="docs/assets/original-integration.webp" alt="Original integration design by Rohith M S" width="100%">

</details>

The service is organized into four boundaries:

1. **Conversation:** the Streamlit simulator accepts a menu choice or free text and retains conversation state across turns.
2. **Interpretation:** LangGraph and LangChain route interactions through agents, extract typed information, retrieve approved FAQ answers and request clarification when required.
3. **Execution:** the scheduling engine plans validated operations without model-controlled SQL. PostgreSQL enforces uniqueness and persists changes atomically.
4. **Delivery and audit:** the outcome becomes the customer's reply, with an optional speech adapter and a separate audit record.

The graph is evaluated once per customer turn. It does not hold an open telephone connection or run a background call center. The caller owns the conversational session state between turns.

### Agent graph

The three agents have separate responsibilities; human review is an explicit terminal node.

```mermaid
flowchart TD
    S([Customer turn]) --> C[Calling agent]
    C -->|Confirm or reschedule details| D[Detail agent]
    C -->|Explicit cancellation| X[Decision agent]
    C -->|Invalid key, no answer, prompt| R[Return response]
    D --> L[LangChain structured extraction]
    L --> V{Validated intent}
    V -->|Complete booking request| X
    V -->|Missing or vague detail| R
    V -->|Question| K[FAQ retrieval]
    K -->|Approved source| R
    K -->|No evidence| H[Human handoff]
    V -->|Urgent or unresolved| H
    X --> P[Schedule transaction]
    P --> R
    H --> R
    R --> E([Outcome and audit])
```

| Node | Input | Output | Source |
| --- | --- | --- | --- |
| Calling agent | Booking, input and consent | Menu decision or route | [calling.py](shramii/calling.py) |
| Detail agent | Free text, shared state | Extraction, clarification, approved answer or escalation | [detail.py](shramii/detail.py) |
| Decision agent | Validated intent and booking details | Verified reservation outcome | [decision.py](shramii/decision.py) |
| Human handoff | Reason and urgency | Escalation disposition | [handoff.py](shramii/handoff.py) |

### Shared conversation state

The graph carries the booking identifier, language, conversation phase, current intent, collected repair details and bounded retry/clarification counters. Each turn receives a fresh event identifier, which connects SQL response logging to the MongoDB audit document.

State is explicit instead of hidden in an unbounded language-model conversation. The simulator supplies the next state to the next invocation.

See [state.py](shramii/state.py) and [graph.py](shramii/graph.py) for the actual schema and conditional edges.

---

## Inside the system

### 1. Structured extraction and language-model boundary

The extraction adapter translates a free-text message into the Pydantic `Extraction` schema. The configured model can use Gemini or local Ollama through LangChain's structured-output interface. Mock mode implements a limited set of deterministic patterns so the architecture is independently testable without an API key.

A real extraction from the rescheduling example above:

```json
{
  "language": "en",
  "intent": "details",
  "appliance_problem": "not cooling",
  "landmark": "school",
  "preferred_slot": "14:00",
  "urgency": "normal",
  "question": null,
  "vague_time": false
}
```

The extraction intent is `details` because the prior menu selection already established the rescheduling intent. LangGraph combines those fields with the previous state. A missing landmark, problem or specific time triggers clarification rather than premature execution.

**Important separation:** the model produces input data for the application, not SQL statements, transaction commands or customer-facing success guarantees.

Code: [extractor.py](shramii/extractor.py) · [prompts.py](shramii/prompts.py) · [models.py](shramii/models.py)

### 2. Closed-domain retrieval and grounded responses

A small, approved knowledge base provides fictional service information in English and Hindi. The retriever normalizes input and matches complete multilingual phrases against FAQ keywords, ranks matches by phrase specificity and rejects missing or ambiguous evidence.

```text
Customer question
    → normalize and match FAQ phrases
    → select unambiguous approved entry
    → answer in the requested language
    → validate generated reply against approved text
          or escalate when no evidence exists
```

The approach is intentionally conservative at this document scale: no vector database, external search or invented repair-price estimates are required. In live-model mode the approved retrieved response is the grounding constraint; the canonical answer remains the safe fallback.

| Example | Result |
| --- | --- |
| “What is the visit fee?” | Approved mock FAQ response with a source identifier |
| “How much will the repair cost?” | No verified quote; human review |

Code: [rag.py](shramii/rag.py) · [faq.json](data/faq.json) · [bilingual examples](data/training.jsonl)

### 3. Deterministic reservation planning

The scheduler is intentionally independent of LangChain and LangGraph. It accepts the active visits, waitlist, booking identifier and requested action, then returns a proposed state change and reason.

For confirmation or a new time:

- Exclude the target booking when computing occupied slots.
- Prefer its existing technician when that technician is free, then consider the remaining technicians in fixed order.
- If no technician is available for the requested time, return valid alternatives without changing the original reservation.
- If a reservation is released by cancellation or successful rescheduling, select an eligible waitlisted customer by priority and customer identifier.
- Exclude customers who opted out, already have an active visit, or specify an incompatible preferred time.

The planner does not persist anything itself. The memory adapter executes it under a lock; the relational adapter executes it within a transaction.

Code: [scheduler.py](shramii/scheduler.py) · [memory.py](shramii/memory.py) · [postgres.py](shramii/postgres.py)

### 4. Transaction safety and the waiting list

A time slot is a shared resource across all conversations. A successful response is emitted only when execution returns a verified outcome.

In the PostgreSQL implementation:

```text
BEGIN
  acquire transaction-scoped advisory lock
  lock target visit, applicable schedule, and waiting-list records
  compute deterministic booking operation
  write changed visit and eligible waitlist allocation
COMMIT
```

The schema also provides the last line of defense against conflicting writes:

```sql
CREATE UNIQUE INDEX IF NOT EXISTS active_technician_slot
ON visits (technician_id, visit_date, slot)
WHERE status <> 'cancelled';
```

The active-customer uniqueness constraint additionally prevents two active visits for the same customer on a date. Both constraints preserve historical cancelled records.

If a transaction fails, the application cannot truthfully report a successful booking; its decision path returns a human-review outcome. If the requested slot is full, the original reservation is retained.

This prototype deliberately serializes schedule modifications using a single advisory lock. That simplifies correctness for a small service operation, but a higher-throughput deployment would need a resource-scoped locking or allocation strategy.

Schema: [sql/schema.sql](sql/schema.sql) · [query recipes](sql/queries.sql)

### 5. Output envelope and browser speech

The operational result is a distinct Pydantic `Outcome` object. For the executed rescheduling scenario, the returned value is:

```json
{
  "status": "rescheduled",
  "reason": "Available slot verified and reserved. Freed slot assigned to W001 by waiting-list priority.",
  "response_text": "Your visit has been moved to 14:00.",
  "alternatives": [],
  "allocated_waitlist": "W001",
  "human_handoff": false
}
```

Only `response_text` enters the optional text-to-speech widget. The other fields remain available to the service desk and audit layer. Speech is produced by the browser's installed voices; no external TTS service or telephone interaction is implied.

Code: [voice.py](shramii/voice.py) · [messages.py](shramii/messages.py)

### 6. Persistence and observability

The relational and document databases serve different access patterns.

| PostgreSQL — authoritative operations | MongoDB — operational history |
| --- | --- |
| Customers and do-not-call preferences | Per-turn conversation text |
| Technicians and scheduled visits | Extracted structured JSON |
| Waiting-list eligibility and status | Outcome, decision reason and escalation |
| Call responses and final schedule | Booking and event identifiers |

The audit writes follow the operational result. SQL scheduling is authoritative; MongoDB persistence is a separate operation. If an audit write fails, the returned state exposes an audit warning rather than claiming that a committed booking failed. The implementation does not claim a distributed transaction across both databases.

A production system should use a durable transactional outbox and idempotent event processing. For current development, [LangSmith](#langsmith-tracing) exposes turn-level traces and intentionally injected failure paths.

---

## Installation

### Run locally in mock mode

No API key is needed. The default configuration uses the same LangGraph, validation and scheduling layers as the database-backed mode, with a limited mock extractor and in-memory stores.

**Windows / PowerShell**

```powershell
git clone https://github.com/rohithsuresh21/shramii-ai-agent.git
cd shramii-ai-agent

python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

Copy-Item .env.example .env
python -m streamlit run app.py
```

<details>
<summary><strong>macOS / Linux</strong></summary>

```bash
git clone https://github.com/rohithsuresh21/shramii-ai-agent.git
cd shramii-ai-agent

python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

cp .env.example .env
python -m streamlit run app.py
```

</details>

Use Python 3.12. Open the address printed by Streamlit, select `B001`, start a simulated call and enter `3`, followed by:

```text
problem: not cooling; landmark: school; 2 PM
```

You'll see the verified reply, extracted JSON, schedule and escalation queue. The browser's **Speak reply** control is optional.

For a non-interactive run covering every scenario:

```bash
python -m shramii.demo
```

### Run with PostgreSQL and MongoDB

Start the included isolated services:

```bash
docker compose up -d
```

Set the storage configuration in `.env`:

```dotenv
STORAGE=database
POSTGRES_DSN=postgresql://shramii:shramii@localhost:5432/shramii_demo
MONGO_URI=mongodb://localhost:27017
MONGO_DATABASE=shramii_demo
```

Initialize the mock database and start the interface:

```bash
python -m shramii.seed
python -m streamlit run app.py
```

The services bind to localhost, use fictional fixtures and are not intended to be exposed to public networks. To deliberately discard the current demo records, use `python -m shramii.seed --reset`.

### Model providers

Choose one provider in `.env`. Storage and model selection are independent.

| Provider | Configuration | Best use |
| --- | --- | --- |
| Mock | `MODEL_PROVIDER=mock` | Repeatable development and automated verification |
| Ollama | `MODEL_PROVIDER=ollama`, `MODEL_NAME=qwen3.5:2b` | Running compatible models on a local machine |
| Gemini | `MODEL_PROVIDER=gemini`, compatible `MODEL_NAME`, `GOOGLE_API_KEY` | Managed structured-output inference |

For Ollama, install the configured model and start the Ollama service. For Gemini, choose an available model that supports the required structured output and add your own key.

<details>
<summary><strong>All configuration variables</strong></summary>

| Variable | Default | Purpose |
| --- | --- | --- |
| `MODEL_PROVIDER` | `mock` | Extraction provider |
| `MODEL_NAME` | `qwen3.5:2b` | Model name for live extraction |
| `GOOGLE_API_KEY` | empty | Gemini credential |
| `STORAGE` | `memory` | Memory or database adapter |
| `POSTGRES_DSN` | local demo DSN | Relational connection |
| `MONGO_URI` | `mongodb://localhost:27017` | Document-store connection |
| `MONGO_DATABASE` | `shramii_demo` | Document database |
| `LANGSMITH_TRACING` | `false` | Enable optional traces |
| `LANGSMITH_API_KEY` | empty | LangSmith credential |
| `LANGSMITH_PROJECT` | `shramii-assignment` | Trace collection |

</details>

Never commit API keys or real customer information. The repository ignores `.env` and local secret files.

### LangSmith tracing

To inspect actual agent execution in LangSmith, enable the following in your local environment:

```dotenv
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=<your-key>
LANGSMITH_PROJECT=shramii-assignment
```

Run `python -m shramii.demo` and inspect `customer_turn`. For the deliberate failure case, the `simulated_model_timeout` trace raises a timeout that the system routes to a human.

Verified, publicly shared mock-mode executions are available in [the LangSmith trace report](docs/traces.md): [successful rescheduling](https://smith.langchain.com/public/943e36fa-2970-44c1-aac8-a42bc9293f13/r) and [failed model call](https://smith.langchain.com/public/eca7c574-7a4a-4ee0-962a-5494e607b93e/r). The failure was deliberately injected; the graph recovered through human handoff.

---

## Verification

The project has both infrastructure-free and live-database verification. Every required customer behavior is asserted by tests, not just described in the documentation.

<p align="center">
  <strong>24 local tests passed &nbsp;·&nbsp; 1 live database test passed in CI &nbsp;·&nbsp; 8/8 required scenarios verified</strong>
</p>

[Verified GitHub Actions run](https://github.com/rohithsuresh21/shramii-ai-agent/actions/runs/52597197813) · [Observed scenario results](docs/test-results.md)

### Behavioral contract

| Customer behavior | Expected response / outcome | State guarantee |
| --- | --- | --- |
| Invalid key `7` | Prompt again; bounded retries | No booking mutation |
| No answer | Record callback disposition | Keep the reservation |
| “Actually, I will not be home” | Clarify whether to cancel or change | No premature cancellation |
| “Come sometime after lunch” | Ask for a specific time | Do not invent a slot |
| Fully occupied slot | Offer alternatives | Original reservation retained |
| Burning smell | Safety message and human escalation | No unsupported diagnosis |
| Unknown repair cost | Approved-source fallback and human review | No fabricated price |
| “Do not call me again” | Persist opt-out | Suppress future simulated calls |

Additional tests cover concurrent scheduling, waitlist priority, extraction schema and Hindi/English FAQ cases, missing details, model timeout, database failure, audit failure, environment loading and the Streamlit conversation.

### Run the quality gates

```bash
python -m pip install -r requirements-dev.txt
ruff check .
ruff format --check .
python -m pytest -q
```

The live PostgreSQL/MongoDB test is skipped when disposable service containers are unavailable. The complete test setup is documented in [tests/README.md](tests/README.md); the [CI workflow](.github/workflows/tests.yml) runs it automatically.

The 24 local tests establish repeatable behavior using the mock provider. They do not establish live multilingual model accuracy or speech quality. The database integration check exercises actual PostgreSQL/MongoDB persistence.

## Repository layout

```text
shramii-ai-agent/
├── app.py                        Streamlit service desk
├── shramii/                      Application and infrastructure
│   ├── graph.py                  Conditional LangGraph workflow
│   ├── calling.py                Call response and consent logic
│   ├── detail.py                 Extraction, FAQ and clarification
│   ├── decision.py               Validated execution interface
│   ├── scheduler.py              Pure booking and waitlist planner
│   ├── extractor.py              Mock, Gemini and Ollama adapters
│   ├── rag.py                    Conservative FAQ retrieval
│   ├── models.py                 Pydantic extraction / outcome
│   ├── postgres.py               Transactional relational storage
│   ├── mongo.py                  Transcript and decision history
│   └── memory.py                 In-memory reference adapters
├── data/                         Approved FAQ and JSONL examples
├── sql/                          Database schema and query recipes
├── tests/                        Unit, scenario and integration tests
├── docs/                         Architecture, evidence, demo runbook
├── compose.yaml                  Local database services
└── .github/workflows/            Automated quality gates
```

| Engineering guide | What it covers |
| --- | --- |
| [Application core](shramii/README.md) | Agent and infrastructure contracts |
| [Data and knowledge](data/README.md) | FAQ records, schema and the ten labeled examples |
| [Database engineering](sql/README.md) | Tables, indexes and inspection queries |
| [Test strategy](tests/README.md) | Reproducibility and live-service checks |
| [Flow design](docs/flow.md) | Routing, shared state and output pipeline |
| [Integration design](docs/integration.md) | Proposed platform API, event delivery and operator interface |
| [Demo runbook](docs/demo.md) | Three-minute walkthrough and trace capture |

## From prototype to deployment

The current implementation solves the bounded scheduling scenario; it is not a production call-center service. The proposed platform integration extends the same separation of language and execution:

```mermaid
flowchart LR
    P[Booking platform] -->|Signed event| A[API boundary]
    A --> Q[Durable queue]
    Q --> G[Agent session]
    G --> S[(PostgreSQL)]
    G --> H[Operator queue]
    S --> O[Transactional outbox]
    O --> M[(MongoDB audit)]
    O --> W[Result webhook]
    W --> P
```

The above integration is **a design proposal, not implemented endpoints**. Priorities for a real deployment include durable conversation checkpoints, authenticated requests, event deduplication, reliable callback jobs, secure telephony adapters, an operator review queue and privacy-aware trace retention. They are deliberately separated from what the code currently guarantees.

## Contributing

Good first contributions include multilingual extraction cases, FAQ retrieval evaluation, additional allocation invariants, durable session storage, event outbox reliability, and model-provider contract tests.

Please use fictional data, include a reproducible test and preserve the system's separation of interpretation and execution. See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

A redistribution license has not yet been selected. Confirm permitted reuse and publication with the repository owner.

---

<p align="center">
  <strong>shramii.</strong><br>
  <sub>Understand the request. Verify the operation. Return the result.</sub>
</p>
