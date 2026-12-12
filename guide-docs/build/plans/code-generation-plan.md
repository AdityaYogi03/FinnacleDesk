# Code Generation Plan — Module 1

## File: `gemini_client.py`

### Step 1: Import RetryError from tenacity
- [x] Add `from tenacity import RetryError` to the existing imports at the top of the file

### Step 2: Define the nested retry wrapper function
- [x] Inside `call_gemini()`, define a nested function `_make_call()` that will perform the actual Gemini API call
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This function will create the client and call `generate_content()`

### Step 3: Create the Gemini client inside the retry wrapper
- [x] Get the API key: `api_key = os.getenv("GEMINI_API_KEY")`
- [x] Create the client: `client = genai.Client(api_key=api_key)`

### Step 4: Call generate_content with correct parameters
- [x] Call `response = client.models.generate_content()`
- [x] Pass `model=MODEL_NAME`
- [x] Pass `contents=message_text`
- [x] Pass `config=types.GenerateContentConfig(system_instruction=system_instruction)`

### Step 5: Return the response from the retry wrapper
- [x] Return the `response` object from `_make_call()`

### Step 6: Add duration tracking in the outer function
- [x] Start timer: `start_time = time.time()`
- [x] Call the retry wrapper inside a try-except block
- [x] Calculate duration after the call completes or fails: `duration = time.time() - start_time`

### Step 7: Extract reply text from response
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] This handles the case where Gemini returns no text

### Step 8: Extract token counts from response
- [x] Read from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

### Step 9: Build the return dictionary
- [x] Create and return the dict with keys: `reply`, `usage_metadata` (nested dict with token counts), and `duration`

### Step 10: Handle retry exhaustion
- [x] Catch `RetryError` in the try-except block
- [x] Raise `GeminiAPIError("Gemini did not respond after 3 attempts.")`

### Step 11: Remove the NotImplementedError
- [x] Delete the existing `raise NotImplementedError(...)` line

---

**Verification after implementation:**
- [x] Run `uv run pytest tests/test_module1.py` — expect all tests pass
- [⚠️] Run `uv run ask.py "What is FinnacleDesk?" --as E012` — expect reply with token counts (needs API key in .env)
- [⚠️] Run `uv run check.py` — expect all checks pass (needs API keys in .env)
