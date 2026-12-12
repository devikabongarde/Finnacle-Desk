# Execution plan – Module 1: `call_gemini()`

## Files that change
| File | What changes |
|---|---|
| `gemini_client.py` | Body of `call_gemini()` filled in — nothing else in the file changes |

## Files that do NOT change
`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, `pyproject.toml`

## Work, in order

**Step 1 — Write the inner retry function**
Inside `call_gemini()`, define a private function `_call()` decorated with tenacity's `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=False)`. It creates the `genai.Client`, calls `client.models.generate_content(...)`, and returns the raw response. Any exception from the call is caught by tenacity and retried. After 3 failures tenacity raises the last exception; `call_gemini()` catches that and raises `GeminiAPIError`.

**Step 2 — Measure duration and extract fields**
In `call_gemini()`, record `start = time.time()` before calling `_call()`, then `duration = time.time() - start` after. Read `reply` from `response.text` (defaulting to `""`). Read the three token counts from `response.usage_metadata`.

**Step 3 — Return the dict**
Return `{"reply": reply, "usage_metadata": {"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}, "duration": duration}`.

## Tests
- Run `uv run pytest tests/test_module1.py` — all 6 non-live tests must pass, live test skipped.
- Run `uv run ask.py "What is FinnacleDesk?" --as E012` — must print a reply with token counts above zero.
- Run `uv run check.py` — every line must show PASS.

## What I will not do
- No changes to any given file.
- No new dependencies.
- No conversation history, image handling, or caching (future modules).
