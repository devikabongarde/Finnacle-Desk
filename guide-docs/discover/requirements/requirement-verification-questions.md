# Requirement verification questions – Module 1

These questions are about two small decisions that affect what I build.
Answer by filling in the `[Answer]:` line under each question.

---

**Q1 — What should `call_gemini()` return when Gemini sends back an empty text field?**

The docstring says `reply` should be `""` if there is no text. I want to confirm that is intentional rather than a bug in the template.

- A. Return `""` for `reply`, exactly as the docstring says. *(my recommendation — it matches the docstring and the tests never send an empty response, so it won't be exercised in the tests anyway)*
- B. Raise `GeminiAPIError` so the desk shows the friendly error reply instead of a blank answer.
- C. Return a fixed fallback string such as `"(no reply)"`.
- D. Other (please describe).

[Answer]:

---

**Q2 — Should the retry catch every exception, or only network/server errors?**

The test `test_a_failure_is_retried` raises a bare `RuntimeError("503 …")`, not a specific HTTP exception. I need to know whether to catch `Exception` broadly or only a specific type.

- A. Catch any `Exception` (broad). This matches the test, which uses a plain `RuntimeError`. *(my recommendation — the locked test requires it, and it still converts everything to `GeminiAPIError` on final failure)*
- B. Catch only `google.api_core.exceptions.GoogleAPIError` (narrow). I would need to adjust the test, but you said the test is locked.
- C. Catch only `Exception` subclasses that are not `GeminiAPIError` itself.
- D. Other (please describe).

[Answer]:

---

## My assumptions (things that don't need an answer, but you should know)

1. **Retry wrapping**: I will apply tenacity's `@retry` decorator directly inside `call_gemini()` on a private inner function, not on `call_gemini()` itself. This keeps the outer `@traceable` decorator working (it wraps the whole call including retries), and the duration in the return dict covers the full elapsed time including any waits.

2. **Duration**: I will use `time.time()` before and after the retry-wrapped call to measure wall-clock seconds. `time` is already imported in the given file.

3. **No new dependencies**: Everything needed (`tenacity`, `google-genai`, `langsmith`, `python-dotenv`) is already in `pyproject.toml`. I will not add any.

4. **Model name stays `gemini-3.5-flash-lite`**: The rules say to keep `MODEL_NAME` as it is. I won't change it even if the name looks unusual; a live API test with a real key will confirm whether it works.
