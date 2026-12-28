# High-level design: LLM Evaluation Platform

## Scope and flow

Versioned golden cases → adapter calls (offline fakes first) → deterministic assertions → optional model judge → latency/token/cost record → CI regression quality gate.

## Components

- **API service:** independently deployable Python/FastAPI service, versioned HTTP contract, health endpoint, strict request validation.
- **Domain:** FastAPI, Python, PostgreSQL, pytest-compatible unit tests, GitHub Actions. No Hugging Face dependency in MVP.
- **Data:** Dataset versions, cases, evaluation runs, per-case score, latency, token and cost metadata. Never store API keys or raw production prompts.
- **Model integration:** external provider behind an adapter; timeouts, token limit and retry budget; no real model calls in CI.
- **Security:** Judge bias, flaky results, unbounded cost, contaminated golden cases, secret logs. Prefer deterministic metrics; track judge/model version; separate evaluation from request path; cap request counts and token output.
- **Operations:** bounded concurrency, request ID, structured logs without prompt bodies/credentials, OpenTelemetry instrumentation in integration milestone. Capture latency, errors, token usage and evaluation drift.
- **Hosting proposal:** Azure Container Apps Consumption, a shared dev environment and independently scoped runtime identities; internal ingress until API authentication is implemented. Neon Postgres per project. Separate CI identity (OIDC, main-only) from runtime identity. Key Vault secret references scoped to the relevant application. More powerful infrastructure (AKS/OpenSearch) only after workload evidence and budget approval.

## Non-goals
Production-grade SLA, real customer/patient data, paid load runs, autonomous remediation, fine-tuning, Hugging Face datasets. Spider integration is deferred for Analytics MVP.

## Success criteria
Deterministic contract tests green; no credentials in code/logs; all domain golden cases measured before calling the MVP complete. Build dataset runner, baseline comparisons, secure evaluation storage and regression gate on Day 5.

The current release only establishes foundational API, fixtures, tests and infrastructure templates. No real auth, model pipeline, or hosted application is claimed.
