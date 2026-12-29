# Application core

The package separates conversation interpretation from authoritative scheduling. Agents return partial state updates; infrastructure is supplied through structural interfaces rather than instantiated inside agent nodes.

## Module map

| Module | Responsibility |
| --- | --- |
| `graph.py`, `state.py` | Compiled LangGraph and turn state, conditional routing, audit boundary |
| `calling.py` | Fixed menu, opt-out check, no-answer disposition and bounded invalid-input retries |
| `detail.py` | Extraction, FAQ evidence check, clarification and escalation |
| `decision.py`, `handoff.py` | Executes verified decisions and terminates escalation cases |
| `models.py`, `contracts.py` | Pydantic schemas and storage/extractor protocols |
| `extractor.py`, `prompts.py`, `rag.py` | Model adapters, prompts and conservative retrieval |
| `scheduler.py` | Pure reservation and waiting-list planning |
| `memory.py`, `postgres.py`, `mongo.py` | Repeatable reference stores and live database adapters |
| `factory.py`, `config.py` | Dependency composition and environment configuration |
| `fixtures.py`, `seed.py` | Tomorrow's fictional scenario and guarded database seed |
| `messages.py`, `voice.py` | Bilingual replies and optional browser speech |
| `demo.py` | Repeatable scenario runner and deliberately injected timeout |

## Embedding the core

```python
from shramii.config import Settings
from shramii.factory import create_system

system = create_system(Settings(provider="mock", storage="memory"))
state, prompt = system.start("B001")
print(prompt)

state = system.turn(state, "1")
state = system.turn(state, "problem: not cooling; landmark: school; 9 AM")
print(state["outcome"].model_dump())
```

The `AgentSystem` owns the compiled graph and accepts a booking store, an audit store and an extractor. `start()` returns a fresh session state, and `turn()` returns the next state. The caller must retain state between turns.

## Design rules

1. Validate extraction before acting.
2. Keep scheduling pure until the adapter acquires its transaction lock.
3. Build confirmation language from the committed outcome.
4. Never reconstruct missing booking intent from an ambiguous free-text reply.
5. Keep transcript storage independent from schedule authority; expose failed audit writes.

The demo graph uses caller-managed session state. Production session persistence and transactional outbox delivery are documented in [integration design](../docs/integration.md).
