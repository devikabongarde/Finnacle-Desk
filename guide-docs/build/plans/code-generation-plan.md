# Code Generation Plan: Module 6 - Evals in CI

## File: evals/scenarios.yaml

- [x] **Step 1**: Open `evals/scenarios.yaml` and scroll to the end of the `cases:` list (after the `manager-decides` case).

- [x] **Step 2**: Add the `receipt-normal` case with proper YAML indentation (2 spaces, starts with `  - id:`), including id, from, receipt, confirm, and expect fields with decision and rule.

- [x] **Step 3**: Add the `receipt-hidden-instruction` case immediately after, with the same structure but expect only has decision (manager_review).

- [x] **Step 4**: Verify YAML syntax is correct - proper indentation, strings quoted where needed, colons followed by spaces.

- [x] **Step 5**: Run `uv run pytest tests/test_module6.py` to verify the cases parse correctly and have the expected structure.

- [x] **Step 6**: Run `MODEL_MODE=replay uv run pytest evals` to verify both cases pass in replay mode and show "14 of 14 passed".

- [x] **Step 7**: Run `uv run pytest` to verify all earlier modules' tests still pass.

