# Execution Plan - Module 2: RAG over the handbook

## Files to Change

### 1. `build_index.py` - `split_into_rules()` function
**What:** Implement the function that splits cleaned handbook text into one passage per rule.

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings (e.g., `### FIN-001 Meals`)
- Extract rule_id (group 1) and title (group 2) from each match
- Slice text between consecutive headings to get each rule's content
- Handle the last rule (extends to end of file)
- Strip whitespace from rule text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why this file:** It already has the download, cleaning, and embedding logic. We're just filling in the one missing piece.

### 2. `handbook_search.py` - `search()` function
**What:** Implement semantic search over the handbook using embeddings and Chroma.

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[...], n_results=TOP_K)` to find closest matches
- Extract results from Chroma's response format
- For each result, calculate `score = max(0, min(1, 1 - distance))`
- Build passage dicts with rule_id, title, text, source (from metadata) and score
- Return list of passages, already sorted best-first by Chroma

**Why this file:** It already has the helpers (open_collection, embed_question). We're adding the query logic.

### 3. `handbook_search.py` - `found_rule_ids()` function
**What:** Filter out hallucinated rule IDs from Gemini's reply.

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- Build a set of rule IDs from the passages list for fast lookup
- Iterate through found IDs, keeping only those in the passages set
- Track seen IDs to avoid duplicates (preserve first-mention order)
- Return list of filtered rule IDs

**Why this file:** This is a pure filtering function related to search results, so it lives with the search logic.

## Files Not Changing

The following files are **given** and remain unchanged:
- `build_index.py`: download, cleaning, embedding, and Chroma storage logic
- `handbook_search.py`: open_collection() and embed_question() helpers
- `handler.py`: entire file (already uses our functions correctly)
- `gemini_client.py`: AI call logic
- `main.py`: FastAPI server
- `ui/`: web interface
- `tests/test_module2.py`: locked test file
- `ask.py`, `check.py`: CLI tools
- Configuration files: `.env`, `pyproject.toml`, `uv.lock`

## Tests to Write

**No new test files planned.** The locked test file `tests/test_module2.py` already covers:
- Splitting into 12 rules with correct structure
- Rule content boundaries (FIN-001 doesn't contain FIN-003)
- Search returns closest match first with score > 0.99
- Passages sorted descending by score with all required fields
- Filtering keeps only real rule IDs from passages
- Handler integration rejects made-up FIN-099

If time permits and testing reveals gaps, we may add `tests/test_module2_extra.py` for edge cases.

## What We Will Not Do

**Out of scope for this module:**
- Change the embedding model or distance metric (already set to cosine)
- Add pagination or score thresholds to search results
- Modify how handler.py formats citations or confidence levels
- Add caching for search results
- Change the handbook format or cleaning logic
- Add a reranking step after initial search
- Modify the web UI or add visualization of search scores
- Add logging beyond what's already in the given files

## Work Order

1. **First:** Implement `split_into_rules()` and verify with `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()`
2. **Second:** Implement `search()` and verify with `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()`
3. **Third:** Implement `found_rule_ids()` and verify with `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()`
4. **Finally:** Run full integration tests: `uv run build_index.py`, `uv run ask.py` commands, and `uv run check.py`

## Estimated Complexity

**Low to medium:** 
- Each function is 10-20 lines of straightforward Python
- Clear inputs/outputs with comprehensive tests
- No external dependencies beyond what's already installed
- Main challenge is understanding Chroma's query response format (documented in their API)
