"""Deterministic evaluation metrics: proxies, not LLM-judge claims."""
import math


def score_case(metric: str, actual: str, expected: str) -> float:
    if metric in {"exact_match", "safety"}:
        return float(actual == expected)
    if metric in {"citation", "groundedness"}:
        # Structured pipe-separated IDs/entities. Groundedness is a set proxy only.
        observed = {s.strip() for s in actual.split("|") if s.strip()}
        required = {s.strip() for s in expected.split("|") if s.strip()}
        if not required:
            raise ValueError("expected set cannot be empty")
        return float(required <= observed if metric == "citation" else observed == required)
    if metric == "latency":
        elapsed, budget = float(actual), float(expected)
        if not all(math.isfinite(v) and v >= 0 for v in (elapsed, budget)):
            raise ValueError("latency values must be finite and nonnegative")
        return float(elapsed <= budget)
    raise ValueError("unsupported metric")
