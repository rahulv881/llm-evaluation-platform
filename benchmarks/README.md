# Bounded load test

Run the script only against an owned dev endpoint, preferably localhost in a GitHub Actions runner. `python benchmarks/health_load.py --requests 20 --concurrency 2`. Reports median and p95, fails when any request fails. 100-request ceiling and 5 concurrent requests; no model calls, no production URLs. Domain performance/load scenarios will be added during integration.
