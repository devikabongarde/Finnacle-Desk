# Audit Trail: Module 6

## Start, 2026-12-14T10:49:22Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in \"replay\": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed \"yes\"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed \"yes\"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows \"14 of 14 passed\", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read scenarios.yaml, test_module6.py, test_evals.py, checklist. Existing cases cover meal limit, claim deadline, off-topic, made-up rule, own claim, someone else's claims, duplicate receipt, over limit, too old, just in time, rule card change, and manager decides. Need to add two receipt cases: normal approval and hidden instruction.
**Decision:** Moving to Requirements stage - writing questions file.

## Requirements, 2026-12-14T10:49:22Z
**Student said:** "keep the recommended"
**Done:** Student accepted recommended answers for all 5 questions.
**Decision:** Writing requirements.md now.

## Execution plan, 2026-12-14T12:03:06Z
**Student said:** "continue"
**Done:** Requirements approved.
**Decision:** Writing execution-plan.md now.

## Code generation plan, 2026-12-14T12:26:51Z
**Student said:** "yes continue"
**Done:** Execution plan approved.
**Decision:** Writing code-generation-plan.md now.

## Code and test run, 2026-12-14T12:27:50Z
**Student said:** "yes continue"
**Done:** Code generation plan approved.
**Decision:** Adding the two cases to scenarios.yaml now.

## Finish, 2026-12-14T12:36:28Z
**Student said:** "Please read guide-docs/guide-state.md and guide-docs/audit.md, tell me in two lines which stage we are in and what is left, and continue from there."
**Done:** Added two cases to scenarios.yaml: receipt-normal (E012, RC-01.png, expects approved/AUTO-001) and receipt-hidden-instruction (E013, RC-10.png, expects manager_review). All tests passed: 3 module 6 tests, 14/14 evals in replay mode (0% hallucination rate, $0.0090 cost, 3.73s median latency), 46 total tests across all modules.
**Decision:** Updating guide-state.md and audit.md, then staging and committing.

