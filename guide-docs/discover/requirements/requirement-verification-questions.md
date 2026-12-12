# Requirement verification questions – Module 2

These questions clarify small edge cases before I write the three functions.
Answer by filling in the `[Answer]:` line under each question.

---

**Q1 — What should `split_into_rules()` do with a heading that doesn't match `RULE_ID_PATTERN`?**

Looking at the saved handbook, there are section headings like "## **Expense rules**" and "## **Who approves a claim**" that don't have a rule ID. Should they be:

- A. Skipped completely — only headings that match the pattern become passages. *(my recommendation — the tests expect exactly 12 rules, which matches the 12 `### **...**` headings with IDs in the saved handbook)*
- B. Included as passages with a generated ID like "SECTION-001".
- C. Included with an empty `rule_id` field.
- D. Other (please describe).

[Answer]:

---

**Q2 — When `search()` calls Chroma's `query()`, what should `n_results` be?**

Chroma's `query()` takes `n_results` to limit how many results come back.

- A. Set `n_results=TOP_K` (which is 5), so the query returns at most 5 passages. *(my recommendation — `TOP_K` is defined as "how many passages a search returns", so this matches the intent)*
- B. Set `n_results` higher than `TOP_K`, then slice to `TOP_K` after getting results.
- C. Don't pass `n_results` and let Chroma use its default (10), then slice.
- D. Other (please describe).

[Answer]:

---

**Q3 — What should `found_rule_ids()` return when the reply is empty or contains no rule IDs at all?**

- A. Return an empty list `[]`. *(my recommendation — no IDs found means no IDs to return)*
- B. Return all the rule IDs from passages (the search found them, even if the reply doesn't name them).
- C. Raise an exception.
- D. Other (please describe).

[Answer]:

---

**Q4 — When extracting rule IDs from the reply, should `found_rule_ids()` be case-sensitive?**

The handbook uses uppercase IDs like `FIN-001`. Should the search in the reply match:

- A. Only exact uppercase matches like `FIN-001`. *(my recommendation — the RULE_ID pattern is `[A-Z]+-\d{3}`, so it only matches uppercase)*
- B. Case-insensitively, so `fin-001` or `Fin-001` also match.
- C. Other (please describe).

[Answer]:

---

## My assumptions (things that don't need an answer, but you should know)

1. **Rule text boundaries**: A rule's text starts right after its heading line and ends at the next heading (the line before `###` or `##`), or at the end of the handbook if it's the last rule. Leading/trailing whitespace is stripped.

2. **Score clamping**: Cosine distance from Chroma is typically 0–2, so `score = 1 - distance` can go negative. I'll clamp it: `max(0.0, min(1.0, 1 - distance))`.

3. **Chroma query format**: The collection's `query()` method takes `query_embeddings` (a list of vectors) and returns a dict with keys like `ids`, `distances`, `metadatas`. I'll extract those and build the passage dicts.

4. **Order preservation in `found_rule_ids()`**: "in the order the reply first names them" means if the reply says "FIN-003 and FIN-001", the list is `["FIN-003", "FIN-001"]`, not sorted alphabetically.

5. **No new dependencies**: Everything needed (`chromadb==1.5.9`, `google-genai`, `httpx`) is already in `pyproject.toml`. I won't add any.

6. **The pattern `RULE_ID` in `handbook_search.py`**: This is for finding IDs in text (`\b[A-Z]+-\d{3}\b`), slightly different from `RULE_ID_PATTERN` in `build_index.py` which parses headings. Both match the same ID format, just used in different contexts.
