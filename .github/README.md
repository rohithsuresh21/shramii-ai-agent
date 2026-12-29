# Repository automation

The GitHub Actions workflow runs formatting, linting and test checks, including an isolated PostgreSQL/MongoDB integration test. Issue and pull-request templates help maintain a reproducible engineering workflow.

| Path | Purpose |
| --- | --- |
| [workflows/](workflows/README.md) | CI checks and disposable integration services |
| [ISSUE_TEMPLATE/](ISSUE_TEMPLATE/README.md) | Bug and improvement report forms |
| [pull_request_template.md](pull_request_template.md) | Review checklist |

Never add live service credentials to a workflow file. The test workflow uses only fictional fixtures and disposable local containers.
