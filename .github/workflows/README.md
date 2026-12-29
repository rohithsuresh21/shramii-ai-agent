# Continuous integration

`tests.yml` runs on pushes and pull requests. It installs development dependencies, checks source formatting, runs the local-mode tests, starts disposable PostgreSQL and MongoDB services, seeds the demo scenario, and runs the live integration test.

A passing workflow verifies the configured infrastructure paths, not live Gemini/Ollama calls or actual phone service. Inspect the job logs to distinguish those results.
