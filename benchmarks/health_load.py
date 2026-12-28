"""Bounded health-only load check; run against an owned development endpoint."""
import argparse
import concurrent.futures
import statistics
import time
import urllib.request


def measure(base_url: str) -> tuple[float, bool]:
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(base_url.rstrip("/") + "/healthz", timeout=5) as response:
            ok = response.status == 200
    except (OSError, ValueError):
        ok = False
    return (time.perf_counter() - start) * 1000, ok


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--requests", type=int, choices=range(1, 101), default=20)
    parser.add_argument("--concurrency", type=int, choices=range(1, 6), default=2)
    args = parser.parse_args()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        results = list(pool.map(measure, [args.base_url] * args.requests))
    durations = sorted(ms for ms, _ in results)
    passed = sum(ok for _, ok in results)
    p95 = durations[max(0, (95 * len(durations) + 99) // 100 - 1)]
    print(f"requests={len(results)} passed={passed} p50_ms={statistics.median(durations):.1f} p95_ms={p95:.1f}")
    raise SystemExit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
