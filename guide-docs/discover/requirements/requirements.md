# Requirements - Module 2: RAG over the handbook

## Goal
Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers finance questions using the company handbook instead of Gemini's general knowledge. The finance team must be able to verify every answer against the handbook, so the desk shows as sources only the rule IDs that the search actually found—never made-up rule IDs like FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook must be split into one passage per rule, extracting the rule ID, title, and text from each rule's heading and content.

- **Input**: Cleaned handbook text with headings like `### FIN-001 Meals`
- **Output**: List of dicts, each with `rule_id` (e.g., "FIN-001"), `title` (e.g., "Meals"), `text` (the rule's content, trimmed), and `full_content` (formatted as `"{rule_id} {title}\n\n{text}"`)
- **Boundary**: A rule's text runs from the end of its heading to the start of the next heading (or end of file for the last rule)
- **Test**: `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules; `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" but not "FIN-003"

### FR2: Search by semantic similarity
Given a question, find the TOP_K (5) most relevant handbook passages using embeddings and cosine similarity.

- **Input**: User's question text
- **Process**: Embed the question, query the Chroma collection, calculate similarity scores
- **Output**: List of passages (up to TOP_K), best match first, each with `rule_id`, `title`, `text`, `source`, and `score` (0 to 1, where 1 is perfect match)
- **Score calculation**: `score = max(0, min(1, 1 - cosine_distance))`—clamped to [0, 1]
- **Test**: `test_the_closest_rule_comes_first()` checks FIN-003 ranks first with score > 0.99 when the fake embedder points there; `test_passages_are_best_first_with_all_their_fields()` checks descending scores and all required fields

### FR3: Filter out hallucinated rule IDs
Extract only the rule IDs from Gemini's reply that the search actually found, in the order the reply first mentions them.

- **Input**: Gemini's reply text and the list of passages from search
- **Process**: Find all rule IDs matching the pattern `[A-Z]+-\d{3}` in the reply, keep only those whose `rule_id` appears in the passages list, preserve first-mention order, no duplicates
- **Output**: List of rule ID strings (e.g., `["FIN-001"]`)
- **Test**: `test_only_rule_ids_the_search_found_are_kept()` checks that "FIN-099" is filtered out; `test_a_made_up_rule_is_never_shown_as_a_source()` confirms handler.py citations list only real sources

## Guardrails

### G1: No invented sources
A rule ID that Gemini mentions but the search never found must NEVER appear in the citations list. This prevents the finance team from wasting time looking for nonexistent rules.

- **Enforcement**: `found_rule_ids()` uses a simple set intersection—only IDs in both the reply and the passages list are returned
- **Test**: `test_a_made_up_rule_is_never_shown_as_a_source()` has Gemini mention "FIN-099", verifies citations contain only "FIN-001"

### G2: Preserve rule boundaries
When splitting rules, each rule's text must stop at the next rule's heading. No rule should include another rule's content.

- **Enforcement**: `split_into_rules()` uses regex to find all headings, then slices text between consecutive heading positions
- **Test**: `test_each_rule_has_its_id_title_and_text()` checks FIN-001's text does not contain "FIN-003"

### G3: No code changes outside scope
Only the three specified functions change. The given helpers (download, embedding, Chroma setup, handler.py logic) remain untouched, and the locked test file is never modified.

- **Enforcement**: Manual code review and adherence to task boundaries
- **Test**: Checklist verification at Execution Plan stage

## How Requirements Are Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1: Split into 12 rules | `test_the_handbook_splits_into_its_12_rules()` | Returns list of 12 dicts with unique rule IDs matching pattern `[A-Z]+-\d{3}` |
| FR1: Rule content boundaries | `test_each_rule_has_its_id_title_and_text()` | FIN-001 contains "2,500", does not contain "FIN-003" |
| FR2: Closest match first | `test_the_closest_rule_comes_first()` | FIN-003 ranks first with score > 0.99 |
| FR2: Sorted, complete results | `test_passages_are_best_first_with_all_their_fields()` | Scores descending, all in [0,1], all fields present, count ≤ TOP_K |
| FR3: Filter made-up IDs | `test_only_rule_ids_the_search_found_are_kept()` | Reply mentions FIN-099 and FIN-001; result is `["FIN-001"]` only |
| G1: No invented sources | `test_a_made_up_rule_is_never_shown_as_a_source()` | Handler citations list FIN-001 only, not FIN-099 |
| All functions work together | `uv run build_index.py` | Ends with "Rules indexed: 12" |
| Integration with handler | `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001 |
| Made-up ID rejected end-to-end | `uv run ask.py "What does rule FIN-099 say?" --as E012` | No citation for FIN-099 |
| Code quality | `uv run check.py` | All checks PASS |
