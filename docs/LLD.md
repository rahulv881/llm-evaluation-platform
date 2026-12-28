# Low-level design: LLM Evaluation Platform

## API contract

| Route | Method | Input / output |
|---|---|---|
| /healthz | GET | Liveness: status and service name only. |
| /v1/capabilities | GET | Stage and feature flags; never reports a dependency as connected. |
| /v1/evals/run | POST | case_id, actual, expected, request_id; baseline response: case_id, metric, passed, score; production run endpoint will take dataset version and model configuration. |

Validation: reject missing and unknown properties with HTTP 422. UUID request ID for correlation; use authenticated caller identity/tenant from verified token once implemented, not request text. Bound inputs. The foundation implements the deterministic exact-match baseline. Do not expose this foundation publicly as an enterprise-authenticated API.

Example request (synthetic):

```json
{
  "case_id": "e01",
  "actual": "2",
  "expected": "2",
  "request_id": "00000000-0000-4000-8000-000000000001"
}
```

## Modules / interfaces

- src/app.py: transport, request models and health, capability and domain contract.
- Future domain service/orchestrator: pure state transitions; typed state containing request id, authorized tenant, input, evidence/results, errors and budget; no raw credentials.
- Future adapters: model, database and/or telemetry; dependency injection for fakes, per-call timeouts and bounded retries.
- migrations/: SQL schema and seed; apply via direct connection using a separate owner/migration role, then use a least-privilege app role and pooled connections. Migration 001 is versioned, apply exactly once.
- evals/: versioned synthetic cases; neither generated outputs nor predictions count as ground truth.

Security and failure: Judge bias, flaky results, unbounded cost, contaminated golden cases, secret logs. Prefer deterministic metrics; track judge/model version; separate evaluation from request path; cap request counts and token output.

## Tests / metrics

Current tests: liveness, input validation, feature flags, contract response, OpenAPI route, golden format. Day-specific tests: e01 exact_match; e02 exact_match; e03 citation; e04 groundedness; e05 latency; e06 safety. Proposed gate: all safety rejections must pass, no tenant leakage, deterministic accuracy ≥ 90% on reviewed cases, p95 reported by workload (not a production SLA), cost and latency tracked once real calls exist.

## Data
Dataset versions, cases, evaluation runs, per-case score, latency, token and cost metadata. Never store API keys or raw production prompts. Do not apply schema or seed to any existing enterprise database. Fixture and migrations are unverified until run within an isolated development branch.

## Runtime flow
Versioned golden cases → adapter calls (offline fakes first) → deterministic assertions → optional model judge → latency/token/cost record → CI regression quality gate.
