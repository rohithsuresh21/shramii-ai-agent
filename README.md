<div align="center">

# Shramii

![Shramii — service operations, from customer conversation to a verified repair visit](docs/assets/cover.png)

### A voice-first service desk with transaction-safe repair scheduling

[![CI](https://github.com/rohithsuresh21/shramii-ai-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/rohithsuresh21/shramii-ai-agent/actions/workflows/tests.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-315B72?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-116B67)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?logo=postgresql&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-7-177D53?logo=mongodb&logoColor=white)

[Quick start](#quick-start) · [Architecture](#architecture) · [Demo scenarios](#demo-scenarios) · [Engineering](#engineering) · [Contributing](#contributing)

</div>

---

A customer confirms a home-appliance repair visit. Another needs to reschedule. A third reports a burning smell. The service team has limited technician availability and a waiting list. Each interaction must be interpreted correctly, reflected in the schedule, and answered without promising something the backend has not committed.

Shramii is a working prototype of this service operation. It combines **bilingual conversational extraction**, **deterministic booking decisions**, and **durable operational records** in one explicitly routed LangGraph workflow.

It is intentionally built around a small, reproducible scenario rather than a live call center. Every customer, booking, fee and technician in the repository is fictional.

## At a glance

| | Capability |
| :--- | :--- |
| **Customer interaction** | Confirm, cancel, reschedule, clarify and opt out using DTMF-style input or English/Hindi text. |
| **Language layer** | LangChain structured output through Gemini or local Ollama; deterministic mock extractor for offline development. |
| **Knowledge retrieval** | Conservative FAQ retrieval, bilingual approved responses and human fallback when evidence is missing. |
| **Scheduling** | Fixed technician slots, serialized PostgreSQL transactions, database-level uniqueness and waitlist assignment. |
| **Operational visibility** | Streamlit service desk, customer-facing response, schedule, decision reasons and human escalation queue. |
| **Verification** | Unit, scenario, concurrency, UI and live database integration tests; optional LangSmith tracing. |

![Shramii system architecture showing the three agents, shared state, scheduling transaction, bilingual retrieval and audit path](docs/assets/architecture.png)

## Why this design?

Language models are useful for understanding people; they are not reliable transactional databases. Shramii draws a strict boundary between interpretation and execution:

- The language layer extracts intent and requested details into a validated schema.
- The decision layer checks the authoritative schedule and executes only supported operations.
- The scheduler moves or releases a reservation atomically and can allocate the newly available slot to an eligible waitlisted customer.
- The customer hears the verified outcome, not an uncommitted proposal.
- The audit store records the conversation and the reason behind the decision.

This separation makes the difficult paths easy to reproduce: working hours, vague requests, unavailable slots, invalid input, unsupported prices and urgent escalation.

## Quick start

Requires Python 3.12 and Git. The default uses mock extraction and memory storage: **no API key, Docker or phone number is necessary.**

### Windows (PowerShell)

```powershell
git clone https://github.com/rohithsuresh21/shramii-ai-agent.git
cd shramii-ai-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m streamlit run app.py
```

### macOS / Linux

```bash
git clone https://github.com/rohithsuresh21/shramii-ai-agent.git
cd shramii-ai-agent
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. Select a booking, start a simulated call, and enter:

```text
1
problem: not cooling; landmark: school; 9 AM
```

The customer reply is displayed beside the structured extraction and tomorrow's updated technician schedule. The **Speak reply** control uses the browser's installed speech voices, where available. It never speaks the raw JSON.

### Reproduce the scenarios without the interface

```bash
python -m shramii.demo
```

The command emits one JSON record per scenario, including status, decision reason, response text and escalation status. It also runs a deliberate model-timeout injection to demonstrate the failure path.

## Architecture

### Three agents, one explicit state

| Agent | Responsibilities | Does not do |
| --- | --- | --- |
| **Calling** | Interpret fixed choices, check opt-out, record no answer and bound invalid-key retries. | Allocate technician slots. |
| **Detail** | Extract problem, landmark, slot and intent; retrieve FAQ; request clarification; recognize urgent cases. | Commit a booking or invent a price. |
| **Decision** | Execute validated requests via the storage adapter and build a response from the outcome. | Interpret arbitrary unvalidated customer instructions. |

Each conversation turn enters the compiled graph with the current booking, intent, extracted details and counters. The simulator supplies that state on the next turn. Human escalation is modeled as a named termination path with a stored reason, not a live operator connection.

```mermaid
flowchart TD
    A[Customer input] --> B[Calling agent]
    B -->|Free text / details| C[Detail agent]
    B -->|Cancel| D[Decision agent]
    B -->|Retry / no answer| E[Record outcome]
    C --> F[LangChain structured extraction]
    F --> G{Outcome}
    G -->|Valid intent| D
    G -->|Missing details| E
    G -->|Question| H[FAQ retrieval]
    H -->|Approved answer| E
    H -->|No evidence| I[Human handoff]
    G -->|Urgent or unresolved| I
    D --> J[Transactional scheduling]
    J --> E
    I --> E
    E --> K[Verified text response and audit]
```

Read the detailed [flow diagram](docs/flow.md) and proposed [booking-platform integration](docs/integration.md).

### From language to an actionable schema

The language model returns an `Extraction` object. It is a typed, validated representation of the customer's request.

```json
{
  "language": "en",
  "intent": "reschedule",
  "appliance_problem": "not cooling",
  "landmark": "school",
  "preferred_slot": "14:00",
  "urgency": "normal",
  "question": null,
  "vague_time": false
}
```

A separate `Outcome` represents what the system actually decided. The following is an illustrative response for an available slot:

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

Only `response_text` is passed to the optional speech widget. The remaining data supports the workflow, schedule and audit.

### Booking lifecycle

![Booking lifecycle: a verified transaction confirms or moves a reservation; conflicts retain the original booking; freed slots can be allocated to waiting customers](docs/assets/booking-lifecycle.png)

The prototype uses four fixed service times per technician. The scheduler plans against active visits, then persists the result inside a PostgreSQL transaction protected by an advisory lock. Partial unique indexes prevent two active bookings from claiming the same technician and slot, even if the application logic is wrong.

A failed reschedule leaves the original reservation intact. Explicit cancellations and successful moves may release a slot; the highest-priority eligible waiting customer is assigned to that slot in the same transaction.

## Run with real infrastructure

### PostgreSQL and MongoDB

```bash
docker compose up -d
```

Set `STORAGE=database` in `.env`, then:

```bash
python -m shramii.seed
python -m streamlit run app.py
```

The Compose services bind to localhost only and use a disposable demo database. Use `python -m shramii.seed --reset` only when you intend to discard the existing demo records.

| Store | Data | Why |
| --- | --- | --- |
| PostgreSQL | Customers, visits, technicians, waitlist, call responses and schedule view | Relational constraints and transactional allocation. |
| MongoDB | Transcript, extraction JSON, outcome and escalation | Flexible audit documents with booking/event identifiers. |

SQL examples and the schema are documented in [sql/](sql/README.md). The Mongo write is separate from the booking transaction; an audit failure is surfaced rather than misrepresented as a failed booking. Production integration should employ a transactional outbox and durable event deduplication.

### Choose a language model

The default `MODEL_PROVIDER=mock` is an explicit reference implementation, not a simulated claim of language-model inference. To enable live language extraction, configure one of these providers:

| Mode | Environment | Notes |
| --- | --- | --- |
| **Mock** | `MODEL_PROVIDER=mock` | Repeatable, free offline tests, limited to supported patterns. |
| **Ollama** | `MODEL_PROVIDER=ollama`, `MODEL_NAME=qwen3.5:2b` | Start Ollama locally and install the model first. |
| **Gemini** | `MODEL_PROVIDER=gemini`, `MODEL_NAME=<structured-output-capable-model>`, `GOOGLE_API_KEY=<your-key>` | Choose an available model for your API account. |

Live model outputs must still pass schema validation. Retrieval-augmented FAQ replies are accepted only when they match the approved source; no-evidence questions go to a human. API credentials must stay in `.env`, which is ignored by Git.

### Tracing

For an optional LangSmith run:

```dotenv
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=<your-key>
LANGSMITH_PROJECT=shramii-assignment
```

Run the demo and inspect the `customer_turn` traces. The injected `simulated_model_timeout` raises an actual test failure inside the extraction boundary; the enclosing workflow recovers by creating a human handoff. Generate real shareable trace links from your own project. This repository does not contain private traces or tokens.

## Demo scenarios

Each case is reproducible with the same mock fixtures: 10 visits, 3 technicians and 4 waitlisted customers.

| # | Customer behavior | Expected outcome |
| ---: | --- | --- |
| 1 | Presses **7** | Invalid input logged; bounded retry. |
| 2 | Does not answer | Callback disposition recorded; reservation retained. |
| 3 | Confirms, then says they will not be home | Clarify whether to cancel or change; do not release prematurely. |
| 4 | “Come sometime after lunch, maybe” | Request an exact service slot. |
| 5 | Requests a fully occupied time | Keep the original visit and offer alternatives. |
| 6 | Reports a burning smell | Safety message and urgent human escalation. |
| 7 | Asks for an unknown repair cost | No invented quote; human handoff. |
| 8 | “Do not call me again” | Persist opt-out and suppress future simulated calls. |

Additional scenarios verify the confirmed/rescheduled happy paths, priority-based allocation, concurrent reschedules, schema validation, grounded FAQ, transaction failures and UI interactions.

## Engineering

### Repository map

| Path | Contents |
| --- | --- |
| [`shramii/`](shramii/README.md) | Core agents, graph, model adapters, storage adapters and scheduler |
| [`data/`](data/README.md) | Bilingual FAQ and 10 labeled JSONL examples |
| [`sql/`](sql/README.md) | Database schema, constraints and inspection queries |
| [`tests/`](tests/README.md) | Verification strategy and scenario suites |
| [`docs/`](docs/README.md) | Architecture, integration, test evidence and runbook |
| [`docs/assets/`](docs/assets/README.md) | Reproducible architecture illustrations and demo visuals |
| [`.github/`](.github/README.md) | CI and contribution templates |
| [`app.py`](app.py) | Streamlit service desk |
| [`compose.yaml`](compose.yaml) | Isolated PostgreSQL and MongoDB services |

### Development workflow

```bash
python -m pip install -r requirements-dev.txt
ruff check .
ruff format --check .
python -m pytest -q
```

To run the live database integration test, use a freshly seeded disposable database and enable `RUN_DATABASE_TESTS=1`. See the [test runbook](tests/README.md) for the exact commands. CI performs this check automatically.

Verified baseline and scenario outcomes are recorded in [docs/test-results.md](docs/test-results.md). The current workflow result is available in [GitHub Actions](https://github.com/rohithsuresh21/shramii-ai-agent/actions/workflows/tests.yml).

### Architectural boundaries

- **No model-controlled database writes.** Booking commands pass through deterministic execution.
- **No unsupported quotes.** The FAQ is the source of approved answers, not a general repair-price model.
- **No hidden live calls.** Text is the default and browser TTS is optional.
- **No multi-database atomicity claim.** SQL scheduling is authoritative; audit writes are monitored separately.
- **No production-readiness claim.** Durable sessions, signed APIs, event deduplication, background callbacks, an outbox, authenticated operator tooling and real telephony remain integration work.

## Contributing

The most useful contributions are small, reproducible, and test-first. Potential areas include additional bilingual extraction cases, retrieval evaluation fixtures, scheduling invariants, a durable event outbox, and better observability without personal data.

Start with [CONTRIBUTING.md](CONTRIBUTING.md) and use the issue or pull-request templates. For security concerns, follow [SECURITY.md](SECURITY.md).

The owner has not yet selected a redistribution license; review the repository's license status before reusing or publishing its code. Repository access and publication remain owner decisions.

---

<div align="center">

Built around the principle that **a customer-facing promise should follow a verified operation.**

[Source](shramii/README.md) · [Design](docs/flow.md) · [Test evidence](docs/test-results.md)

</div>
