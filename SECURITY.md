# Security and privacy

Shramii is a mock-data prototype, not a production booking service.

## Reporting

Report a possible vulnerability privately to the repository owner through GitHub's private vulnerability reporting feature if enabled. Do not include credentials, private transcripts or exploit details in a public issue. If that feature is unavailable, contact the owner privately.

Include the affected module, a reproducible description using fictional data, expected behavior, and actual behavior.

## Scope and safeguards

- The default configuration uses memory adapters and fictional data.
- The local Compose services bind to localhost and use demo credentials only.
- API keys belong in the ignored `.env` file; never commit them.
- The scheduler validates and commits operations independently of model output.
- Audit failures are reported separately from booking outcomes.
- A production deployment requires authentication, managed secrets, transport security, durable delivery, retention policy and redaction of customer data.

The repository does not provide a security guarantee or production service-level commitment.
