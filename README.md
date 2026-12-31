# LLM Evaluation Platform

Versioned golden cases → adapter calls (offline fakes first) → deterministic assertions → optional model judge → latency/token/cost record → CI regression quality gate.

**Status:** Synthetic MVP baseline (not production-ready). Single and batch deterministic exact-match, citation, entity-set groundedness proxy, latency budget and safety equality scorers.

- HLD: [docs/HLD.md](docs/HLD.md)
- LLD and API contracts: [docs/LLD.md](docs/LLD.md)
- System diagram: [docs/architecture.md](docs/architecture.md)
- Deployment: [infra/README.md](infra/README.md)
- Evaluation plan: [evals/README.md](evals/README.md)
- Synthetic schema and seed: [migrations](migrations/)

## Cloud development loop

Feature branch → pull request → GitHub Actions lint/test/container/infra build → review → merge → manually approved dev deployment → smoke/evaluation tests. Cloud CI runs without Azure or OpenAI credentials; the existing manual OIDC smoke test runs only on main.

## Reproduce locally (optional, not required for cloud CI)

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
docker compose up --build
curl http://127.0.0.1:8000/healthz
```

Swagger: /docs. The synthetic contracts are visible in /openapi.json. No public deployed endpoint yet. All sample material is fictional. License selection is pending owner approval.

## Verified scope and limitations

Versioned run comparison includes supplied latency, token and cost measurements with unknown values preserved. No durable runs, model invocation/judging or PostgreSQL integration yet. Azure Bicep remains staged; no paid resources or live hosted endpoint claimed.

Execute the versioned 12-case synthetic regression suite with `python -m unittest discover -s tests -v`. For loopback API load smoke, start Uvicorn in demo mode then run `python -m benchmarks.domain_load --requests 40 --concurrency 4`. Results exclude live model and database latency.
