# Requirements – Module 2: RAG over the handbook

## Goal
Fill three functions so FinnacleDesk can answer Finance questions from the company handbook instead of from Gemini's memory, showing as sources only the rules that the search actually found — never a made-up ID like FIN-099.

---

## Functional requirements

**FR-1 — Split the handbook into one passage per rule**
`split_into_rules(text)` in `build_index.py` parses the handbook using the given `RULE_ID_PATTERN` regex (matches `### **FIN-001 Meals**` style headings). Each rule's text runs from the end of its heading to the start of the next heading (or end of file), with whitespace trimmed. Return a list of dicts, one per rule, each with: `rule_id` (e.g., "FIN-001"), `title` (e.g., "Meals"), `text` (the rule's body), and `full_content` (formatted as `"{rule_id} {title}\n\n{text}"` for embedding). Section headings without IDs are skipped.
_Test: `test_the_handbook_splits_into_its_12_rules`, `test_each_rule_has_its_id_title_and_text` check 12 rules total, each with correct fields, text stopping at the next heading._

**FR-2 — Search the handbook for the closest passages**
`search(question)` in `handbook_search.py` takes a question string, embeds it with the given `embed_question()`, queries the Chroma collection (opened with the given `open_collection()`) for the `TOP_K` (5) closest passages, and returns them as a list of dicts, best match first. Each dict has: `rule_id`, `title`, `text`, `source` (from metadata), and `score` (0 to 1, computed as `max(0, min(1, 1 - cosine_distance))`).
_Tests: `test_the_closest_rule_comes_first`, `test_passages_are_best_first_with_all_their_fields` check order, score range, and all required fields._

**FR-3 — Keep only rule IDs the search found**
`found_rule_ids(reply, passages)` in `handbook_search.py` extracts all rule IDs from the reply text (using the given `RULE_ID` pattern, case-sensitive uppercase only like `FIN-001`), filters to keep only those that appear in the `passages` list (by checking each passage's `rule_id` field), and returns them in the order the reply first mentions them (not alphabetically sorted). If the reply has no IDs or none match, return an empty list.
_Tests: `test_only_rule_ids_the_search_found_are_kept`, `test_a_made_up_rule_is_never_shown_as_a_source` verify that made-up IDs like FIN-099 are never returned._

---

## Guardrails (what must never happen)

| Rule | How the code enforces it |
|---|---|
| A made-up rule ID (e.g., FIN-099) must never be shown as a source | `found_rule_ids()` only returns IDs that exist in the `passages` list; it checks each extracted ID against `passages` before including it |
| Rule text must not swallow the next rule | `split_into_rules()` stops each rule's text at the next heading, found by searching for the next match of `RULE_ID_PATTERN` |
| Score must stay between 0 and 1 | `search()` clamps the computed score with `max(0.0, min(1.0, 1 - distance))` |
| The given helpers, download, embedding must not be changed | Only the three specified function bodies are written; all other code in `build_index.py` and `handbook_search.py` stays untouched |

---

## Scope
Only the bodies of three functions change:
- `split_into_rules()` in `build_index.py`
- `search()` and `found_rule_ids()` in `handbook_search.py`

No other files are modified.
