# Code generation plan – Module 1: `call_gemini()`

One file changes: `gemini_client.py`. Only the body of `call_gemini()` is written; every other line in the file stays exactly as given.

---

## Steps

- [x] **Step 1 – Record start time**
  First line of `call_gemini()`: `start = time.time()`.
  (`time` is already imported in the given file.)

- [x] **Step 2 – Define the inner retry function `_call()`**
  Inside `call_gemini()`, define:
  ```python
  @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
  def _call():
      client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
      return client.models.generate_content(
          model=MODEL_NAME,
          contents=message_text,
          config=types.GenerateContentConfig(system_instruction=system_instruction),
      )
  ```
  `retry`, `stop_after_attempt`, and `wait_exponential` are already imported from tenacity in the given file.
  Because `_call` is a closure, it can read `message_text` and `system_instruction` from the outer function without being passed as arguments.

- [x] **Step 3 – Call `_call()`, catch total failure, measure duration**
  ```python
  try:
      response = _call()
  except Exception as exc:
      raise GeminiAPIError(f"Gemini failed after 3 attempts: {exc}") from exc
  finally:
      duration = time.time() - start
  ```
  If all 3 tenacity attempts fail, tenacity re-raises the last exception; we catch it here and wrap it in `GeminiAPIError`.
  `duration` is recorded in `finally` so it covers all attempts including failed ones.

- [x] **Step 4 – Extract reply and token counts**
  ```python
  reply = response.text or ""
  meta = response.usage_metadata
  usage = {
      "input_tokens":  meta.prompt_token_count,
      "output_tokens": meta.candidates_token_count,
      "total_tokens":  meta.total_token_count,
  }
  ```
  Read directly from the response — never estimated or invented.

- [x] **Step 5 – Return the dict**
  ```python
  return {"reply": reply, "usage_metadata": usage, "duration": duration}
  ```

---

## Why this structure (plain explanation)

- **Inner function `_call()`**: tenacity's `@retry` decorator needs to wrap the thing it retries. If we put `@retry` on `call_gemini()` itself, LangSmith's `@traceable` would only see one attempt — it would miss the retries. By retrying an inner function, `@traceable` on the outer function sees the full picture including all retry time.
- **`finally` for duration**: if the call eventually succeeds after one retry, we still want the total time including the wait. `finally` runs whether the call succeeded or raised.
- **`response.text or ""`**: the Google SDK's `text` property is `None` when no candidate is returned; `or ""` gives us a safe empty string without a crash.
