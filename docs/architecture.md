# Architecture

```mermaid
flowchart TD
    C[Authorized client - future] --> API[FastAPI contract]
    API --> D[Domain orchestration - future]
    D --> T[Scoped data or evidence adapter]
    D --> M[Model adapter - future]
    T --> DB[(Project Postgres - synthetic)]
    M --> KV[Key Vault via runtime identity]
    E[Offline evaluator] -. golden cases / metrics .-> API
    CI[GitHub Actions CI] --> IMG[Build / test container]
    IMG -. approved deployment .-> API
```

Current progression: health and contract → reviewed domain design → functional MVP → integration. Model and database adapters are deliberately not connected to the API at Day 1.
