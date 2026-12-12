# Requirement Verification Questions — Module 1

Please fill in an `[Answer]: A` line for each question. I've marked my recommended option and explained why.

---

**Q1. What should `call_gemini()` return when Gemini's response has no text?**

The docstring says `reply` should be `""` (empty string) when there is no text in the response. The tests don't check the empty-text case directly, but `handler.py` uses `result["reply"]` without a None-guard.

- A) Return `""` (empty string) — matches the docstring, safe for handler.py ✅ **(recommended)**
- B) Return `None`
- C) Raise a `GeminiAPIError`
- D) Return a default string like `"(no reply)"`
- E) Other (please describe)

[Answer]: A

---

**Q2. When all 3 attempts fail, what message should `GeminiAPIError` carry?**

The rules say "a short message". The tests only check that `GeminiAPIError` is raised, not the message text.

- A) `"Gemini did not respond after 3 attempts."` ✅ **(recommended)** — specific, one sentence
- B) `"Service unavailable."`
- C) The original exception message from the last failure
- D) No message (empty string)
- E) Other (please describe)

[Answer]: A

---

**Q3. Should the duration clock start before the first attempt, or just around the single successful (or final) call?**

The docstring says "the seconds the call took, **including any retries**", which means the clock should cover all attempts.

- A) Start before the first attempt, stop after the last one (success or final failure) ✅ **(recommended)** — matches "including any retries"
- B) Time only the successful attempt
- C) Time only the last attempt
- D) Other (please describe)

[Answer]: A

---

**Assumptions I am making (no question needed):**

1. `MODEL_NAME = "gemini-3.5-flash-lite"` stays as given; I won't change it.
2. The `@traceable` decorator and all imports in `gemini_client.py` stay as given; I only fill the function body.
3. The retry logic lives **inside** `call_gemini()` using a nested function decorated with `@retry`, so the `@traceable` outer function records the total call (all retries as one trace).
4. The key is read from the environment inside the function body each time, using `os.getenv("GEMINI_API_KEY")`, never stored in a module-level variable where it could leak.
5. `pyproject.toml` versions are not changed unless a PyPI check shows a pinned version doesn't exist.
