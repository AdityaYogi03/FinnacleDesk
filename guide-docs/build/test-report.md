# Test Report - Module 2: RAG over the handbook

## Unit Tests: tests/test_module2.py

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ All tests passed

```
===================================== test session starts =====================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Aditya\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collected 7 items                                                                              
tests\test_module2.py ......s                                                            [100%]
================================ 6 passed, 1 skipped in 2.83s =================================
```

**Analysis:**
- **6 tests passed**: All unit tests for splitting, searching, and filtering functions work correctly
- **1 test skipped**: The live test (marked with `@pytest.mark.live`) was skipped as expected—it requires `RUN_LIVE=1` environment variable

**Tests verified:**
1. ✅ Handbook splits into exactly 12 rules with valid IDs
2. ✅ Each rule has correct structure (rule_id, title, text, full_content)
3. ✅ Rule content boundaries respected (FIN-001 doesn't contain FIN-003)
4. ✅ Search returns closest match first with high score
5. ✅ Search results sorted descending with all required fields
6. ✅ Filtering removes made-up rule IDs (FIN-099 filtered out, FIN-001 kept)

## Integration Test: build_index.py

**Command:** `uv run build_index.py`

**Result:** ✅ Successfully indexed 12 rules

**Key output:**
```
2026-12-12 16:42:42,815 - __main__ - INFO - ✓ Index building complete!
2026-12-12 16:42:42,815 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-12 16:42:42,815 - __main__ - INFO -   - Index: chroma_data/
2026-12-12 16:42:42,815 - __main__ - INFO -   - Rules indexed: 12
```

**Analysis:**
- Handbook downloaded successfully (3,916 characters)
- All 12 passages embedded with Gemini (embedding-2 model)
- ChromaDB collection created with cosine distance metric
- Index stored to `chroma_data/` directory

## End-to-End Test 1: Real rule citation

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ FIN-001 cited correctly

**Key output:**
```json
{
  "reply": "Your meal limit depends on your grade, as set out in rule HR-017 (FIN-001):\n\n* **Grade 1:** ₹1,500 per meal (the whole bill)\n* **Grade 2:** ₹2,000 per meal (the whole bill)\n* **Grade 3:** ₹2,500 per meal (the whole bill)",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Analysis:**
- Search found FIN-001 as best match (score 0.71)
- Gemini's reply mentions FIN-001
- Citation list contains only FIN-001 (the rule the reply actually mentions)
- Confidence level is "verified" (score ≥ 0.7)

## End-to-End Test 2: Made-up rule rejection

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ FIN-099 correctly NOT cited

**Key output:**
```json
{
  "reply": "The provided handbook passages do not contain a rule with the ID FIN-099. If you have questions regarding this, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Analysis:**
- No `citations` field in response (meaning no rules were cited)
- Gemini correctly stated FIN-099 is not in the handbook
- Even though the reply text mentions "FIN-099", it doesn't appear in citations because the search never found it
- Confidence is "unsure" with note explaining no handbook rule was cited
- This is the critical guardrail: **made-up rule IDs never appear as sources**

## Code Quality Check

**Command:** `uv run check.py`

**Result:** ✅ All 8 checks passed

**Output:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Checks verified:**
1. ✅ All .env settings have values
2. ✅ GET / returns the chat page
3. ✅ GET /api/employees returns staff list
4. ✅ POST /api/chat returns reply, steps, usage
5. ✅ Gemini answers test question
6. ✅ LangSmith tracing is configured
7. ✅ handle() returns a reply
8. ✅ Handbook index exists

## Summary

All requirements met:
- **FR1**: Handbook splits into 12 rules with correct structure ✅
- **FR2**: Search returns TOP_K passages sorted by similarity score (0 to 1) ✅
- **FR3**: Only real rule IDs from search results appear in citations ✅
- **G1**: Made-up rule IDs (like FIN-099) never appear as sources ✅
- **G2**: Rule boundaries preserved (each rule's text stops at next heading) ✅
- **G3**: Only the three specified functions changed ✅

The RAG system is working correctly: it finds relevant handbook passages, gives them to Gemini as context, and shows only legitimate sources to the finance team.
