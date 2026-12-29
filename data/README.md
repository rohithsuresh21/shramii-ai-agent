# Knowledge and extraction fixtures

All records are fictional. This folder intentionally contains no customer names, addresses, phone numbers or service-company information.

| File | Purpose |
| --- | --- |
| `faq.json` | Four approved bilingual answers: inspection fee, payment methods, service warranty and service hours |
| `training.jsonl` | Ten manually defined input/output examples for English and Hindi structured extraction |

## FAQ format

Each record has a stable `id`, an array of matching phrases, and approved `en` / `hi` response text. The retrieval layer ranks matching phrases conservatively; an unknown or tied result does not produce a price.

The displayed amount is a **mock estimate for an inspection only**, not a real repair quote. Review the schema and tests before editing the knowledge base.

## JSONL format

Each line is a complete JSON object with an input and a schema-valid output:

```json
{"input":"Cancel my visit","output":{"language":"en","intent":"cancel","appliance_problem":null,"landmark":null,"preferred_slot":null,"urgency":"normal","question":null,"vague_time":false}}
```

These are sample supervised extraction records. They are not a fine-tuned model, benchmark dataset or claim of training. Run `python -m pytest -q tests/test_language_rag.py` to verify the data against the implemented schema.
