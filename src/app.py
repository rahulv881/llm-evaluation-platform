"""Synthetic MVP: no external service or secret access on import."""
from typing import Literal
from uuid import UUID

from fastapi import FastAPI, HTTPException

from src.mvp import score_case
from pydantic import BaseModel, ConfigDict, Field

SERVICE = "llm-evaluation-platform"
app = FastAPI(title="LLM Evaluation Platform", version="0.2.0", description="Portfolio MVP; synthetic data only.")


class EvaluationQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    metric: Literal["exact_match", "citation", "groundedness", "latency", "safety"] = "exact_match"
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
        "stage": "synthetic_mvp",
        "external_dependencies_enabled": False,
        "domain_execution_enabled": True,
    }


@app.post("/v1/evals/run")
def evaluate(request: EvaluationQuery) -> dict[str, str | bool | float]:
    try:
        score = score_case(request.metric, request.actual, request.expected)
    except ValueError:
        raise HTTPException(status_code=422, detail="Invalid metric inputs") from None
    return {"case_id": request.case_id, "metric": request.metric, "passed": score == 1, "score": score}


class BatchQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cases: list[EvaluationQuery] = Field(min_length=1, max_length=100)


@app.post("/v1/evals/batch")
def batch(request: BatchQuery) -> dict:
    if len({case.case_id for case in request.cases}) != len(request.cases):
        raise HTTPException(422, "Duplicate case ID")
    results = [evaluate(case) for case in request.cases]
    return {"results": results, "pass_rate": sum(r["score"] for r in results) / len(results)}

