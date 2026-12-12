# Execution Plan — Module 1

## Files to Change

**1. `gemini_client.py`** (only file changed)
- Fill the body of `call_gemini(message_text, system_instruction)`
- Keep all existing imports, `MODEL_NAME`, `GeminiAPIError`, and the `@traceable` decorator unchanged
- Add the retry logic and Gemini API call inside the function body

## What I Will Build

**Retry wrapper**  
A nested function inside `call_gemini()` decorated with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` that wraps the actual Gemini API call. This keeps the outer `@traceable` function recording one trace that covers all retry attempts.

**Gemini API call**  
Inside the retry wrapper:
1. Create the client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
2. Call `client.models.generate_content()` with:
   - `model=MODEL_NAME`
   - `contents=message_text`
   - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
3. Extract the reply text (or `""` if none)
4. Extract token counts from `usage_metadata`
5. Return the response object

**Duration tracking**  
Start a timer with `time.time()` before calling the retry wrapper, stop after it returns (or raises), and calculate the duration.

**Error handling**  
Catch `tenacity.RetryError` after all 3 attempts fail, and raise `GeminiAPIError("Gemini did not respond after 3 attempts.")`

**Return structure**  
Return a dict with `reply`, `usage_metadata` (with `input_tokens`, `output_tokens`, `total_tokens`), and `duration`.

## Tests I Will Run

1. **`uv run pytest tests/test_module1.py`** — All 7 tests must pass (the live test is skipped unless `RUN_LIVE=1`)
2. **`uv run ask.py "What is FinnacleDesk?" --as E012`** — Must print a reply with real token counts > 0
3. **`uv run check.py`** — All 7 checks must pass

## What I Will Not Do

- Change any other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, `pyproject.toml`)
- Change the `@traceable` decorator, imports, or `MODEL_NAME` in `gemini_client.py`
- Add logging that prints the API key
- Create user stories (not requested for this module)

## Work Units

This is one small unit of work: fill one function body in one file, approximately 30-40 lines of code.
