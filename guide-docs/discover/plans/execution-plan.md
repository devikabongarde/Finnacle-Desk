# Execution Plan: Module 5 - Signed Links and "First Click Wins"

## What I will build

Fill in four functions in `links.py` to create cryptographically signed approval links and ensure only the first decision is recorded. These functions give the manager control: links can't be forged, and decisions can't be changed.

## Files I will change

1. **links.py**: Replace the four `raise NotImplementedError(...)` lines with complete implementations of `sign()`, `make_token()`, `check_token()`, and `record_decision()`.

That's it. Only this one file changes.

## Implementation steps

### Step 1: Implement sign()
- Import `hmac` and `hashlib` at the top of the file.
- Encode the payload as UTF-8 bytes.
- Create HMAC-SHA256 signature using `hmac.new(key, payload_bytes, hashlib.sha256)`.
- Return the signature as lowercase hexadecimal with `.hexdigest()`.

### Step 2: Implement make_token()
- Build the payload: `f"{claim_id}.{decision}.{expires_at}"`.
- Call `sign(payload, key)` to get the signature.
- Return `f"{payload}.{signature}"` (the four parts joined by dots).

### Step 3: Implement check_token() - form validation
- Check if token is empty or None: return `("invalid", "", "")`.
- Split the token by dots: should have exactly 4 parts.
- Extract claim_id, decision, expiry_str, signature.
- Validate form with regex or manual checks:
  - Claim ID matches `EXP-\d+`
  - Decision is "approve" or "reject"
  - Expiry is all digits
  - Signature is exactly 64 hex characters (lowercase)
- If any validation fails: return `("invalid", "", "")`.

### Step 4: Implement check_token() - signature validation
- Reconstruct the payload: `f"{claim_id}.{decision}.{expiry_str}"`.
- Compute the expected signature: `sign(payload, key)`.
- Compare using `hmac.compare_digest(expected_signature, token_signature)`.
- If signatures don't match: return `("invalid", "", "")`.

### Step 5: Implement check_token() - expiry validation
- Parse expiry_str to int: `expires_at = int(expiry_str)`.
- Compare `now >= expires_at`.
- If expired: return `("expired", claim_id, decision)`.
- If still valid: return `("ok", claim_id, decision)`.

### Step 6: Implement record_decision()
- Execute one UPDATE with a WHERE clause that includes both claim_id and status:
  ```sql
  UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'
  ```
- Get the cursor from `conn.execute(...)`.
- Check `cursor.rowcount`: if 1, return `True`; if 0, return `False`.
- Do not commit.

## Tests I will run

1. **Unit tests**: `uv run pytest tests/test_module5.py` - must pass all 11 tests.
2. **Regression tests**: `uv run pytest` - all earlier modules' tests must still pass.
3. **Integration test**: `uv run approvals.py list` - should show waiting claim with links.
4. **Decision test**: `uv run approvals.py decide "<approve link>"` - first time prints "Decision recorded: approved", second time prints "Decision already recorded".
5. **Linting**: `uv run check.py` - all 8 checks must pass.

## What I will not do

- No changes to `approvals.py`, `approval_pages.py`, `tests/test_module5.py`, or any other files.
- No commit of `data/approval.key` (already in `.gitignore`).
- No logging, printing, or storing the secret key.
- No transaction management in `record_decision()` - `approvals.py` owns the transaction.
- No extra validation beyond what the docstrings specify.

## Total scope

Four functions in one file. The implementation is about 60-70 lines total: imports, HMAC signing, token building, three-stage validation (form, signature, expiry), and one guarded UPDATE.

