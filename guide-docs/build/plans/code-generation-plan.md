# Code generation plan – Module 2: RAG over the handbook

Three functions to fill, in two files. Only the function bodies are written; every other line stays as given.

---

## Steps

### `split_into_rules()` in `build_index.py`

- [x] **Step 1 – Find all rule headings**
  Use `RULE_ID_PATTERN.finditer(text)` to get an iterator of match objects. Convert to a list so we can access them by index (needed to find where the next rule starts).
  ```python
  matches = list(RULE_ID_PATTERN.finditer(text))
  ```

- [x] **Step 2 – Extract each rule's fields**
  Loop over matches with index. For each match:
  - `rule_id = match.group(1)` (the ID like "FIN-001")
  - `title = match.group(2)` (the title like "Meals")
  - `start = match.end()` (where the heading ends, text starts)
  - `end = matches[i+1].start()` if there's a next match, else `len(text)` (end of handbook)
  - `text_content = text[start:end].strip()` (the rule's body, whitespace trimmed)
  - `full_content = f"{rule_id} {title}\n\n{text_content}"` (what gets embedded)
  
  Append `{"rule_id": rule_id, "title": title, "text": text_content, "full_content": full_content}` to a results list.

- [x] **Step 3 – Return the list**
  Return the results list (12 dicts for the saved handbook).

---

### `search()` in `handbook_search.py`

- [x] **Step 4 – Embed the question**
  ```python
  query_vector = embed_question(question)
  ```

- [x] **Step 5 – Query the Chroma collection**
  ```python
  collection = open_collection()
  results = collection.query(query_embeddings=[query_vector], n_results=TOP_K)
  ```
  Chroma returns a dict with `ids`, `distances`, `metadatas`, each a list-of-lists (one inner list per query).

- [x] **Step 6 – Extract the first (and only) query's results**
  ```python
  ids = results["ids"][0]
  distances = results["distances"][0]
  metadatas = results["metadatas"][0]
  ```

- [x] **Step 7 – Build passage dicts with scores**
  Loop over `zip(ids, distances, metadatas)`. For each `(rule_id, distance, meta)`:
  - Compute `score = max(0.0, min(1.0, 1.0 - distance))` (clamp to 0–1)
  - Build dict: `{"rule_id": meta["rule_id"], "title": meta["title"], "text": meta["text"], "source": meta["source"], "score": score}`
  
  Append to a passages list.

- [x] **Step 8 – Return the passages**
  Return the passages list (already best-first from Chroma).

---

### `found_rule_ids()` in `handbook_search.py`

- [x] **Step 9 – Extract rule IDs from the reply**
  ```python
  mentioned_ids = RULE_ID.findall(reply)
  ```
  This uses the given `RULE_ID` pattern (`\b[A-Z]+-\d{3}\b`), which finds uppercase IDs like `FIN-001`.

- [x] **Step 10 – Build a set of IDs the search found**
  ```python
  found_set = {p["rule_id"] for p in passages}
  ```

- [x] **Step 11 – Filter to keep only found IDs, preserving order and deduplicating**
  ```python
  seen = set()
  result = []
  for rule_id in mentioned_ids:
      if rule_id in found_set and rule_id not in seen:
          result.append(rule_id)
          seen.add(rule_id)
  ```
  This keeps the order the reply first mentions each ID, and prevents duplicates if the reply mentions an ID multiple times.

- [x] **Step 12 – Return the filtered list**
  Return `result`.

---

## Why this structure (plain explanation)

### `split_into_rules()`
- **`finditer()` instead of `findall()`**: We need the position where each heading starts (to know where the previous rule's text ends). `finditer()` gives match objects with `.start()` and `.end()`, while `findall()` only gives the matched strings.
- **List conversion**: We need to look ahead to the next match to find where each rule's text ends, so we convert the iterator to a list for indexed access.

### `search()`
- **Lists-of-lists**: Chroma's `query()` can handle multiple query vectors at once, so it returns lists-of-lists (one inner list per query). We only have one query, so we extract `[0]` from each.
- **Score clamping**: Cosine distance is typically 0–2 (0 = identical, 2 = opposite). `1 - distance` gives similarity (1 = identical, -1 = opposite), but can go negative or above 1 for edge cases. Clamping keeps it in the 0–1 range the UI expects.

### `found_rule_ids()`
- **Set for fast lookup**: Checking `if rule_id in found_set` is O(1) with a set, vs O(n) if we checked the passages list each time.
- **Order preservation with deduplication**: We iterate `mentioned_ids` (reply order), skip IDs we've already added (`seen` set), and skip IDs the search didn't find (`found_set`). This gives the order the reply first mentions each ID, with no duplicates.
