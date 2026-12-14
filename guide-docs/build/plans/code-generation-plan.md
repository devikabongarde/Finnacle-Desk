# Code Generation Plan: Module 5 - Signed Links and "First Click Wins"

## File: links.py

- [x] **Step 1**: Import `hmac` and `hashlib` at the top of the file.

- [x] **Step 2**: Implement `sign()`: encode payload as UTF-8, create HMAC-SHA256 with `hmac.new(key, payload_bytes, hashlib.sha256)`, return `.hexdigest()`.

- [x] **Step 3**: Implement `make_token()`: build payload `f"{claim_id}.{decision}.{expires_at}"`, call `sign(payload, key)`, return `f"{payload}.{signature}"`.

- [x] **Step 4**: Implement `check_token()` form validation: split token by dots (must have 4 parts), validate claim_id matches `EXP-\d+`, decision is "approve" or "reject", expiry is digits, signature is 64 hex chars. Return `("invalid", "", "")` if any check fails.

- [x] **Step 5**: Implement `check_token()` signature validation: reconstruct payload, compute expected signature with `sign()`, compare using `hmac.compare_digest(expected, token_sig)`. Return `("invalid", "", "")` if mismatch.

- [x] **Step 6**: Implement `check_token()` expiry validation: parse expiry to int, compare `now >= expires_at`. Return `("expired", claim_id, decision)` if expired, else `("ok", claim_id, decision)`.

- [x] **Step 7**: Implement `record_decision()`: execute UPDATE with WHERE clause `claim_id = ? AND status = 'manager_review'`, setting status to new_status and decided_by to 'manager'. Return `cursor.rowcount == 1`.

- [x] **Step 8**: Run `uv run pytest tests/test_module5.py` to verify all 11 tests pass.

- [x] **Step 9**: Run `uv run pytest` to verify all earlier modules' tests still pass.

- [x] **Step 10**: Run `uv run check.py` to verify linting passes.

