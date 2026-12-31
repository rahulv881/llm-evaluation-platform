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



class MeasuredCase(EvaluationQuery):
    latency_ms: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    cost_usd: float | None = Field(default=None, ge=0, allow_inf_nan=False)


class RegressionRun(BaseModel):
    model_config = ConfigDict(extra="forbid")
    dataset_id: str = Field(min_length=1, max_length=100)
    version: str = Field(min_length=1, max_length=100)
    model_id: str = Field(min_length=1, max_length=100)
    cases: list[MeasuredCase] = Field(min_length=1, max_length=100)


class CompareQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    baseline: RegressionRun
    candidate: RegressionRun


def summarize(run: RegressionRun) -> dict:
    results = [evaluate(case) for case in run.cases]
    summary = {"model_id": run.model_id, "pass_rate": sum(r["score"] for r in results) / len(results)}
    for field in ("latency_ms", "input_tokens", "output_tokens", "cost_usd"):
        values = [getattr(case, field) for case in run.cases]
        # Unknown measurement must stay unknown, never impute zero cost/tokens.
        summary[field + "_total"] = sum(values) if all(v is not None for v in values) else None
    return summary


@app.post("/v1/evals/compare")
def compare(request: CompareQuery) -> dict:
    baseline, candidate = request.baseline, request.candidate
    left = {c.case_id: (c.metric, c.expected) for c in baseline.cases}
    right = {c.case_id: (c.metric, c.expected) for c in candidate.cases}
    if ((baseline.dataset_id, baseline.version) != (candidate.dataset_id, candidate.version)
            or left != right or len(left) != len(baseline.cases) or len(right) != len(candidate.cases)):
        raise HTTPException(422, "Runs must use identical unique golden cases and dataset version")
    old, new = summarize(baseline), summarize(candidate)
    return {"dataset_id": baseline.dataset_id, "version": baseline.version,
            "baseline": old, "candidate": new, "pass_rate_delta": new["pass_rate"] - old["pass_rate"]}
