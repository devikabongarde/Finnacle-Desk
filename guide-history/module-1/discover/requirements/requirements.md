# Requirements – Module 1: `call_gemini()`

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can ask Gemini one question and get back the answer, the real token counts, and how long the call took — retrying automatically when Gemini is busy.

---

## Functional requirements

**FR-1 — Make the call**
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.
_Test: `test_it_sends_the_question_and_the_instruction` checks the model name, contents, and config._

**FR-2 — Return the right shape**
Return a dict with:
- `reply`: the answer text, or `""` if Gemini returns nothing.
- `usage_metadata`: `{"input_tokens": <prompt_token_count>, "output_tokens": <candidates_token_count>, "total_tokens": <total_token_count>}`, read directly from `response.usage_metadata`. Never estimate or invent these numbers.
- `duration`: wall-clock seconds (float) from before the first attempt to after success.

_Tests: `test_it_returns_the_answer`, `test_it_returns_the_real_token_counts`, `test_it_reports_how_long_the_call_took`._

**FR-3 — Retry on failure**
If a call raises any `Exception`, try again. Allow at most 3 attempts in total, waiting a little longer between each one (tenacity `stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`). After 3 failures, raise `GeminiAPIError` with a short message.
_Tests: `test_a_failure_is_retried`, `test_it_gives_up_after_three_attempts`._

---

## Guardrails (what must never happen)

| Rule | How the code enforces it |
|---|---|
| The API key must never be printed, logged, or written to any file | The key is read only via `os.getenv("GEMINI_API_KEY")` and passed directly to `genai.Client`; it is never stored in a variable that is logged or returned |
| Token counts must never be invented | They are read from `response.usage_metadata` only; no arithmetic or fallback values |
| The `@traceable` decorator must stay untouched | Only the function body is changed; the decorator line and signature are not touched |

---

## Scope
Only the body of `call_gemini()` in `gemini_client.py` changes. No other file is modified.
