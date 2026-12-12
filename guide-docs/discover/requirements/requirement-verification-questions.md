# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting the handbook into rules, should we include the rule heading (e.g., "### FIN-001 Meals") in the rule's text field, or only the content that follows?

**Options:**
- A) Include the heading in the text field
- B) Only the content after the heading (recommended)
- C) Include heading in text but remove formatting markers
- D) Other (please describe)

**Recommendation:** B - The docstring says "text runs from the end of its heading", and the test checks that FIN-003 doesn't appear in FIN-001's text. The full_content field already combines rule_id, title and text with proper formatting.

**[B]:**


---

## Question 2: Whitespace handling in rule text
How should we handle leading/trailing whitespace and multiple blank lines in a rule's text?

**Options:**
- A) Keep all whitespace exactly as found (recommended)
- B) Strip leading/trailing whitespace only
- C) Normalize all whitespace (single spaces, single newlines)
- D) Other (please describe)

**Recommendation:** B - The docstring mentions "with spaces trimmed", which typically means strip() on the text. This keeps the content clean without altering internal formatting.

**[B]:**

---

## Question 3: Search score boundary enforcement
When calculating score = 1 - distance, should we clamp negative values to 0?

**Options:**
- A) Yes, clamp to [0, 1] range (recommended)
- B) No, return raw 1 - distance even if negative
- C) Treat negative as 0, but allow > 1
- D) Other (please describe)

**Recommendation:** A - The requirement says "kept between 0 and 1". Cosine distance should be [0, 2], so 1 - distance gives [-1, 1], but we should clamp to [0, 1] to handle any edge cases.

**[A]:**

---

## Question 4: Rule ID extraction in found_rule_ids
Should we extract rule IDs case-sensitively, and what if the reply mentions a partial ID like "FIN-1" or "fin-001"?

**Options:**
- A) Exact match only: uppercase letters, hyphen, exactly 3 digits (recommended)
- B) Case-insensitive matching, normalize to uppercase
- C) Match FIN-1, FIN-01, FIN-001 as the same rule
- D) Other (please describe)

**Recommendation:** A - The given RULE_ID pattern is `\b[A-Z]+-\d{3}\b`, which is strict. The test shows "FIN-099" and "FIN-001" as exact formats. We should use the same pattern for extraction.

**[A]:**

---

## Question 5: Order of rule IDs in found_rule_ids
When a rule ID appears multiple times in the reply, should it appear multiple times in the result?

**Options:**
- A) Each ID appears once, in order of first mention (recommended)
- B) Each ID appears once, in order of last mention
- C) Each ID can appear multiple times
- D) Other (please describe)

**Recommendation:** A - The docstring says "in the order the reply first names them", which implies first occurrence only, no duplicates.

**[A]:**

---

## Question 6: Empty search results handling
If Chroma returns fewer than TOP_K results (or zero results), should we return what we got or pad with empty entries?

**Options:**
- A) Return whatever Chroma gives us, even if empty (recommended)
- B) Always return exactly TOP_K results, padding if needed
- C) Raise an error if no results
- D) Other (please describe)

**Recommendation:** A - The test says "len(passages) <= handbook_search.TOP_K", which allows fewer results. If the index is small or no matches exist, return what we find.

**[A]:**

---

## Assumptions

1. **Chroma collection structure**: The collection is already created with cosine distance metric ("hnsw:space": "cosine") by build_index.py, so search results will have cosine distances.

2. **Rule heading format**: All rules follow the pattern `### **RULE-ID Title**` (after cleaning removes the bold markers to become `### RULE-ID Title`), so RULE_ID_PATTERN will reliably find all headings.

3. **Last rule handling**: The last rule in the handbook extends to the end of the file (no next heading), so we need to handle that boundary case.

4. **Metadata fields**: The metadata stored in Chroma (rule_id, title, text, source) exactly matches what search() should return, plus the computed score.

5. **Question embedding**: The embed_question() helper is already set up with RETRIEVAL_QUERY task type, matching the RETRIEVAL_DOCUMENT used for passages.

6. **No pre-filtering**: The search returns the TOP_K closest matches without any score threshold filtering - even low-scoring matches are returned if they're in the top K.
