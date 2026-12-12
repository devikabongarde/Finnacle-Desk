# Execution plan – Module 2: RAG over the handbook

## Files that change
| File | What changes |
|---|---|
| `build_index.py` | Body of `split_into_rules()` filled in — nothing else in the file changes |
| `handbook_search.py` | Bodies of `search()` and `found_rule_ids()` filled in — nothing else in the file changes |

## Files that do NOT change
`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `gemini_client.py`, `tests/test_module2.py`, `pyproject.toml`, and all the given helpers in `build_index.py` and `handbook_search.py` (download, cleaning, embedding, `open_collection()`, `embed_question()`).

## Work, in order

**Step 1 — Fill `split_into_rules()` in `build_index.py`**
Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings. For each match, extract `rule_id` (group 1) and `title` (group 2). The text for each rule runs from the end of its heading line to the start of the next heading (the position of the next match, or end of string for the last rule). Strip whitespace. Build `full_content` as `f"{rule_id} {title}\n\n{text}"`. Return the list of 12 dicts.

**Step 2 — Fill `search()` in `handbook_search.py`**
Call `embed_question(question)` to get the query vector. Call `open_collection()` to get the Chroma collection. Call `collection.query(query_embeddings=[query_vector], n_results=TOP_K)` to get the closest passages. Chroma returns a dict with `ids`, `distances`, `metadatas` as lists-of-lists (one inner list per query; we have one query). Extract the first inner list from each. For each result, build a dict with metadata fields (`rule_id`, `title`, `text`, `source`) and compute `score = max(0.0, min(1.0, 1.0 - distance))`. Return the list (already best-first from Chroma).

**Step 3 — Fill `found_rule_ids()` in `handbook_search.py`**
Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text. Build a set of IDs that appear in `passages` (extract from each `passage["rule_id"]`). Filter the extracted IDs to keep only those in the set, preserving order (use a list comprehension with an `if id in found_set` check, and deduplicate by tracking seen IDs). Return the filtered list.

## Tests
- Run `uv run pytest tests/test_module2.py` — all 6 non-live tests must pass, live test skipped.
- Run `uv run build_index.py` — must end with "Rules indexed: 12".
- Run `uv run ask.py "What is my meal limit?" --as E012` — must cite FIN-001, citations list only rules the reply names.
- Run `uv run ask.py "What does rule FIN-099 say?" --as E012` — must show no citation for FIN-099.
- Run `uv run check.py` — every line must show PASS.

## What I will not do
- No changes to any given helper, the download, the embedding, or the Chroma storage logic.
- No new dependencies.
- No conversation history, image handling, or caching (future modules).
- No changes to `handler.py`'s citation or confidence logic (it already works, using the functions I'm filling).
