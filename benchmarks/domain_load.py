"""Bounded API load smoke. Local synthetic runner only; no paid inference."""
import argparse
import concurrent.futures
import json
import statistics
import time
import urllib.request
from pathlib import Path


ROUTE = "/v1/evals/run"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--requests", type=int, choices=range(1, 101), default=40)
    parser.add_argument("--concurrency", type=int, choices=range(1, 6), default=4)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    payload = json.loads((root / "evals/executable_golden.json").read_text())["cases"][0]
    url = f"http://127.0.0.1:{args.port}" + ROUTE

    def run(_):
        t = time.perf_counter()
        try:
            req = urllib.request.Request(url, data=json.dumps(payload["input"]).encode(),
                                         headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=5) as response:
                body = json.load(response)
            expected = payload["expected"]
            ok = all(body.get(k) == v for k, v in expected.items() if k not in {"citation_ids", "answer_contains"})
            if "citation_ids" in expected:
                ok = ok and sorted(c["citation"] for c in body["citations"]) == sorted(expected["citation_ids"])
            if "answer_contains" in expected:
                ok = ok and expected["answer_contains"] in body["answer"]
        except (OSError, ValueError, KeyError):
            ok = False
        return (time.perf_counter() - t) * 1000, ok

    start = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        results = list(pool.map(run, range(args.requests)))
    elapsed = time.perf_counter() - start
    times = sorted(x[0] for x in results)
    passed = sum(x[1] for x in results)
    print(json.dumps({"requests": len(results), "passed": passed, "concurrency": args.concurrency,
                      "rps": round(len(results) / elapsed, 2), "p50_ms": round(statistics.median(times), 2),
                      "p95_ms": round(times[(95 * len(times) + 99) // 100 - 1], 2),
                      "p99_ms": round(times[(99 * len(times) + 99) // 100 - 1], 2)}))
    raise SystemExit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
