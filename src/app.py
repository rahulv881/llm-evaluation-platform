"""Day 1 foundation: no external service or secret access on import."""
from uuid import UUID

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

SERVICE = "llm-evaluation-platform"
app = FastAPI(title="LLM Evaluation Platform", version="0.1.0", description="Portfolio foundation; synthetic data only.")


class EvaluationQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    case_id: str = Field(min_length=1, max_length=100)
    actual: str = Field(max_length=4000)
    expected: str = Field(max_length=4000)
    request_id: UUID


@app.get("/healthz")
def health() -> dict[str, str]:
    return {"status": "ok", "service": SERVICE}


@app.get("/v1/capabilities")
def capabilities() -> dict[str, str | bool]:
    return {
        "service": SERVICE,
        "stage": "foundation",
        "external_dependencies_enabled": False,
        "domain_execution_enabled": True,
    }


@app.post("/v1/evals/run")
def evaluate(request: EvaluationQuery) -> dict[str, str | bool | float]:
    passed = request.actual == request.expected
    return {"case_id": request.case_id, "metric": "exact_match", "passed": passed, "score": float(passed)}
