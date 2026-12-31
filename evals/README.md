# Evaluation

The original proposed golden dataset is retained. `executable_golden.json` contains 12 executable synthetic cases with typed API inputs and expected response fields. Run `python -m unittest discover -s tests -v`. The suite checks deterministic behavior only; these results are not evidence of open-model accuracy or production readiness. Owner review and expanded independent labels pending.
