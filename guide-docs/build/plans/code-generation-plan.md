# Code Generation Plan - Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Read the existing build_index.py to understand RULE_ID_PATTERN and context
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all headings with positions
- [x] Convert matches to a list to access them sequentially
- [x] Loop through matches, extracting rule_id (group 1) and title (group 2)
- [x] For each rule, slice text from end of current heading to start of next heading (or end of text)
- [x] Strip whitespace from sliced text
- [x] Build full_content string as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list of rule dicts

**Why first:** The other functions depend on understanding rule structure. Getting the data format right sets the foundation.

## Step 2: Implement search() in handbook_search.py
- [x] Read handbook_search.py to understand TOP_K, RULE_ID pattern, and helper functions
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection object
- [x] Execute `collection.query(query_embeddings=[embedding], n_results=TOP_K, include=["metadatas", "distances"])`
- [x] Extract ids, metadatas, and distances from query result (Chroma returns nested lists)
- [x] Loop through results (zip ids, metadatas, distances together)
- [x] For each result: calculate `score = max(0.0, min(1.0, 1.0 - distance))`
- [x] Build passage dict with rule_id, title, text, source (from metadata), and score
- [x] Return list of passage dicts (already sorted best-first by Chroma)

**Why second:** Search is the core RAG operation. We need it working before we can filter its results.

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Use `RULE_ID.findall(reply)` to extract all rule ID strings from the reply
- [x] Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Create empty list for result and empty set for tracking seen IDs
- [x] Loop through extracted IDs in order
- [x] For each ID: if it's in passages set AND not in seen set, add to result and mark as seen
- [x] Return the result list

**Why third:** This is the simplest function and depends on search results structure. Doing it last lets us verify the full pipeline.

## Step 4: Run tests and verify integration
- [x] Run `uv run pytest tests/test_module2.py -v` and confirm all non-live tests pass
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 appears in citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify FIN-099 does NOT appear in citations
- [x] Run `uv run check.py` and verify all checks pass
- [x] Review any errors and fix them

**Why last:** Integration testing confirms all three functions work together correctly with the existing handler code.

## Implementation Notes

**For split_into_rules:**
- The cleaned text has headings like `### FIN-001 Meals` (not `### **FIN-001** Meals` - cleaning removes bold)
- Each match object has `.start()` and `.end()` for position, and `.group(1)`, `.group(2)` for captures
- Text slicing: `text[match.end():next_match.start()]` gets content between headings
- For the last rule: `text[match.end():]` gets everything to the end

**For search:**
- Chroma's query returns: `{"ids": [[...]], "metadatas": [[...]], "distances": [[...]]}`
- Need to unpack the outer list (Chroma supports batch queries, we're doing one query)
- Access with `result["ids"][0]`, `result["metadatas"][0]`, `result["distances"][0]`
- Metadata dicts already have rule_id, title, text, source keys from build_index.py

**For found_rule_ids:**
- `RULE_ID` regex is already defined: `re.compile(r"\b[A-Z]+-\d{3}\b")`
- `findall()` returns all matching strings, in order of appearance
- Using a set for seen tracking gives O(1) lookup and prevents duplicates
