# LLM Evaluation Platform

Versioned golden cases → adapter calls (offline fakes first) → deterministic assertions → optional model judge → latency/token/cost record → CI regression quality gate.

**Status:** Day 1 foundation, not a production-ready MVP. Exact-match baseline is implemented; model-driven evaluation is pending. No external credentials needed for tests.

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
