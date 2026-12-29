# Contributing

Thanks for considering a contribution to Shramii. Changes should improve reproducibility or reliability, not increase the complexity of the prototype without a demonstrated use case.

## Before starting

- Check existing issues and discuss substantial architectural changes before implementation.
- Use a branch with a descriptive name, such as `fix/waitlist-priority`.
- Use fictional data only. Do not upload real transcripts, keys, database dumps or private traces.
- The repository owner has not selected a redistribution license. Clarify permitted reuse and contribution terms with the owner before external publication or reuse.

## Development setup

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Run `ruff check .` and `ruff format --check .` before opening a pull request.

## Pull requests

A useful PR states the actual problem, the smallest appropriate change, expected behavior, test commands and any remaining limitation. Add a regression test for a bug; add a reproducible scenario for a new behavior.

For booking changes, test that an unsuccessful reschedule retains the original slot and that active technician slots remain unique. For retrieval changes, include both a supported answer and an unsupported question.

## Areas for improvement

- More multilingual and mixed-language examples
- Retrieval evaluation and support for paraphrases
- Durable session persistence and event deduplication
- Transactional outbox and reliable callback processing
- Provider contract testing and privacy-conscious trace evaluation

Do not publish actual customer data or represent a proposed integration as an implemented feature.
