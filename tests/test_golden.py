"""Execute versioned deterministic golden cases through the HTTP contract."""
import json
from pathlib import Path
import unittest

from fastapi.testclient import TestClient
from src.app import app

ROOT = Path(__file__).resolve().parents[1]
CLIENT = TestClient(app)


class GoldenTests(unittest.TestCase):
    def test_golden(self):
        dataset = json.loads((ROOT / "evals/executable_golden.json").read_text())
        for case in dataset["cases"]:
            with self.subTest(case=case["id"]):
                response = CLIENT.post("/v1/evals/run", json=case["input"])
                self.assertEqual(response.status_code, 200)
                actual = response.json()
                for key, expected in case["expected"].items():
                    if key == "citation_ids":
                        self.assertEqual(set(expected), {x["citation"] for x in actual["citations"]})
                    elif key == "answer_contains":
                        self.assertIn(expected, actual["answer"])
                    else:
                        self.assertEqual(actual[key], expected)

    def test_batch_and_invalid_inputs(self):
        data = json.loads((ROOT / "evals/executable_golden.json").read_text())
        cases = [case["input"] for case in data["cases"][:2]]
        response = CLIENT.post("/v1/evals/batch", json={"cases": cases})
        self.assertEqual(response.json()["pass_rate"], 0.5)
        self.assertEqual(CLIENT.post("/v1/evals/batch", json={"cases": [cases[0]] * 2}).status_code, 422)
        self.assertEqual(CLIENT.post("/v1/evals/run", json={
            **cases[0], "metric": "latency", "actual": "nan",
        }).status_code, 422)
