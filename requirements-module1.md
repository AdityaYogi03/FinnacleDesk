# Requirements — Module 1: The Gemini Call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send each employee's question to Gemini and receive an answer with accurate token counts and cost tracking.

## Functional Requirements

**FR1. Send question to Gemini and return answer**  
`call_gemini()` creates a Gemini client using the API key from the environment (`os.getenv("GEMINI_API_KEY")`), calls `client.models.generate_content()` with the given message text, system instruction, and `MODEL_NAME`, and returns the reply text. If Gemini's response contains no text, return an empty string `""`.

*Test:* The test suite checks that the function returns `"Hello from Gemini."` from the fake client, and that an empty-text response returns `""`.

---

**FR2. Return real token counts**  
Read `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response's `usage_metadata`. Return them in a dict as `input_tokens`, `output_tokens`, and `total_tokens`. Never estimate or invent token counts.

*Test:* `test_it_returns_the_real_token_counts()` verifies the returned dict matches `{"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}` from the fake response.

---

**FR3. Retry on failure, up to 3 attempts**  
If Gemini returns an error (for example, 503 overloaded), wait a moment and try again. Allow at most 3 attempts total, with exponentially growing wait times (minimum 1 second, maximum 4 seconds, multiplier 1). Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

*Test:* `test_a_failure_is_retried()` sends one failure then success, expecting 2 calls. `test_it_gives_up_after_three_attempts()` sends 5 failures, expecting exactly 3 attempts before `GeminiAPIError` is raised.

---

**FR4. Raise GeminiAPIError after 3 failures**  
If all 3 attempts fail, raise `GeminiAPIError` with the message `"Gemini did not respond after 3 attempts."` `handler.py` will catch this and show the employee a friendly reply.

*Test:* The test suite checks that `GeminiAPIError` is raised after 3 failures, with exactly 3 calls made.

---

**FR5. Report call duration including retries**  
Time the entire call from before the first attempt to after the last attempt (success or final failure), and return the duration in seconds as a float or int.

*Test:* `test_it_reports_how_long_the_call_took()` verifies `duration >= 0`.

---

**FR6. Send correct model, message, and instruction**  
Pass `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)` to `generate_content()`.

*Test:* `test_it_sends_the_question_and_the_instruction()` inspects the sent call and verifies the model name, message text in contents, and system instruction in config.

---

## Guardrails

**G1. API key stays in .env**  
The key is read from the environment using `os.getenv("GEMINI_API_KEY")` inside the function body. It is never printed, logged, or written to any file. At Finish, a grep of staged files must find no hardcoded keys.

*Enforcement:* The key is loaded from `.env` by `load_dotenv()` at module level (already given). The function reads it from the environment each time. The Finish stage runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` and expects no matches.

---

**G2. Keep given code unchanged**  
The `@traceable` decorator, all imports, `MODEL_NAME`, and `GeminiAPIError` in `gemini_client.py` stay as given. All files in `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, and `pyproject.toml` remain unchanged.

*Enforcement:* Code review before commit. Only `gemini_client.py` appears in the git diff (plus any new test file you create).

---

**G3. LangSmith cost tracking works**  
The `@traceable` decorator on `call_gemini()` must remain in place so LangSmith records each call's tokens and cost. The returned dict must include the `usage_metadata` key with token counts for LangSmith to read.

*Enforcement:* The decorator stays on the outer function, and the returned dict structure matches what `handler.py` expects and what the tests check.

---

## Return Value Structure

```python
{
    "reply": str,  # The answer text, or "" if none
    "usage_metadata": {
        "input_tokens": int,
        "output_tokens": int,
        "total_tokens": int
    },
    "duration": float  # Seconds including all retries
}
```

---

## Success Criteria

1. `uv run pytest tests/test_module1.py` — all tests pass (live test skipped without RUN_LIVE=1)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` — prints a reply with token counts > 0
3. `uv run check.py` — every check passes
