# Verification strategy

The default suite uses the mock extractor and in-memory adapters with the real compiled LangGraph. Infrastructure-dependent verification is opt-in locally and runs with disposable containers in CI.

| Suite | Contracts exercised |
| --- | --- |
| `test_required_cases.py` | All eight assignment scenarios |
| `test_scheduling.py` | Initial fixture shape, slot conflicts, waitlist and concurrent allocation |
| `test_language_rag.py` | Hindi/English extraction, FAQ grounding and JSONL schema |
| `test_reliability.py` | Bounded retries and clarification, timeout, DB failure and audit failure |
| `test_config.py` | Environment configuration at instantiation |
| `test_ui.py` | Streamlit session start and simulated reply |
| `test_database_optional.py` | Real PostgreSQL booking and MongoDB escalation persistence |

## Local checks

```bash
python -m pip install -r requirements-dev.txt
ruff check .
ruff format --check .
python -m pytest -q
```

## Live integration test

Start the demo services, set `STORAGE=database`, and seed the fresh demo database.

PowerShell:

```powershell
docker compose up -d
$env:STORAGE = "database"
python -m shramii.seed
$env:RUN_DATABASE_TESTS = "1"
python -m pytest -q tests/test_database_optional.py
```

Bash:

```bash
docker compose up -d
STORAGE=database python -m shramii.seed
STORAGE=database RUN_DATABASE_TESTS=1 python -m pytest -q tests/test_database_optional.py
```

The integration test changes the seeded schedule; use a fresh database or an intentionally reset demo. Do not run against production systems. A skipped live integration test in the default local run is expected. See [recorded results](../docs/test-results.md) and the latest CI workflow for execution evidence.
