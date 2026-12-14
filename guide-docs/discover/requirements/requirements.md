# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal
Build four functions in `links.py` to create and validate cryptographically signed approval links, and ensure that only the first decision on a claim is recorded. No AI, no guesswork—the manager's decision flows directly into code that can't be fooled by forged links or race conditions.

## Functional Requirements

### FR-1: Sign a payload with HMAC-SHA256
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload (a UTF-8 string) using the secret key (bytes), returning 64 lowercase hexadecimal characters.

**Why HMAC-SHA256:** A cryptographic signature that only someone with the secret key can create. Changing even one character in the payload produces a completely different signature, making forgery impossible without the key.

**Why hex format:** 64 hex characters (representing 32 bytes) is the standard readable format. The tests expect lowercase hex.

**Test:** `test_the_signature_is_hmac_sha256_in_hex`

### FR-2: Make a signed token
`make_token(claim_id, decision, expires_at, key)` builds a token in the exact form `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots.

**Token structure:**
- `claim_id`: like "EXP-0035"
- `decision`: "approve" or "reject"
- `expires_at`: Unix timestamp (seconds since 1970, UTC), as digits
- `signature`: 64 hex characters from signing the first three parts

**Example:** `EXP-0035.approve.1800172800.c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c`

**Test:** `test_a_good_link_works`

### FR-3: Validate token form
`check_token(token, key, now)` first checks the token's form before any expensive operations:
- Claim ID matches `EXP-\d+`
- Decision is "approve" or "reject"
- Expiry is digits
- Signature is exactly 64 lowercase hex characters
- Token has exactly 3 dots separating 4 parts

**If form is invalid:** Return `("invalid", "", "")` immediately, without checking the signature.

**Why validate form first:** Fail fast on obvious errors. Don't waste CPU on HMAC computation for garbage input.

**Test:** `test_a_badly_formed_token_is_refused`

### FR-4: Validate token signature
After form validation passes, `check_token()` recomputes the signature by signing `claim_id.decision.expires_at` and compares it to the token's signature using `hmac.compare_digest()`, never `==`.

**If signature doesn't match:** Return `("invalid", "", "")`.

**Why `hmac.compare_digest()`:** Normal `==` comparison returns faster when characters differ early, leaking timing information that helps attackers guess signatures character by character. `compare_digest()` takes constant time regardless of where the difference is.

**Test:** `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`

### FR-5: Validate token expiry
After signature validation passes, `check_token()` compares `now >= expires_at`.

**If expired:** Return `("expired", claim_id, decision)` - note that claim_id and decision are returned even though the link is expired.

**If still valid:** Return `("ok", claim_id, decision)`.

**Why return claim_id and decision for expired:** The manager sees what they were trying to do, even though the link timed out.

**Test:** `test_an_expired_link_is_refused`

### FR-6: Record decision atomically ("first click wins")
`record_decision(conn, claim_id, new_status)` executes one UPDATE statement:
```sql
UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'
```

**Check the row count:** If 1 row changed, return `True` (this click was first). If 0 rows changed, return `False` (already decided or not waiting).

**Why one guarded UPDATE:** Two managers clicking at the same instant both see `status = 'manager_review'` if you read first. With a guarded UPDATE, only one succeeds because the first UPDATE changes the status, making the second UPDATE's WHERE clause fail.

**No commit:** The function doesn't commit. `approvals.py` owns the transaction and commits after recording the decision in both tables.

**Test:** `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`, `test_a_claim_that_is_not_waiting_is_never_changed`

## Guardrails

### G-1: Timing attacks are prevented
Signature comparison uses `hmac.compare_digest()` instead of `==`. Normal string comparison leaks timing: if the first character differs, it returns faster than if the first 10 characters match. An attacker measuring response times can guess signatures byte by byte. `compare_digest()` takes the same time regardless of where the mismatch is.

**How enforced:** Use `hmac.compare_digest(computed_signature, token_signature)` in `check_token()`.

**Test:** Code review (the tests can't measure timing reliably).

### G-2: Race conditions are impossible
Two simultaneous decisions don't create conflicting records. The WHERE clause `status = 'manager_review'` ensures only one UPDATE succeeds. No gap between reading status and writing the decision where another click could slip in.

**How enforced:** One UPDATE with WHERE clause, check `cursor.rowcount`, never read-then-write.

**Test:** `test_a_second_click_changes_nothing` (simulates the second click).

### G-3: The secret key never leaks
The key is loaded by `approvals.py`, passed to these functions, and never printed, logged, or committed to git. `data/approval.key` is already in `.gitignore`.

**How enforced:** These functions only receive the key as a parameter and use it for HMAC. They never print or store it. Git ignores the key file.

**Test:** Manual check that `data/approval.key` is not staged; checklist item.

### G-4: Invalid input fails safely
Malformed tokens, forged signatures, wrong keys, and expired links all return a clear error. No exception, no crash, no partial acceptance.

**How enforced:** Each validation step returns a tuple with outcome, claim_id, and decision. Invalid cases return `("invalid", "", "")` or `("expired", claim_id, decision)`.

**Test:** `test_a_changed_letter_is_refused`, `test_a_badly_formed_token_is_refused`, `test_an_expired_link_is_refused`

## How Each Requirement Will Be Tested

| Requirement | Test method | Expected result |
|---|---|---|
| FR-1: HMAC-SHA256 signature | pytest: sign known payloads | Exact 64-char hex strings match test vectors |
| FR-2: Token structure | pytest: make and parse tokens | Token has 4 parts separated by dots, signature validates |
| FR-3: Form validation | pytest: malformed tokens | Returns ("invalid", "", "") without checking signature |
| FR-4: Signature validation | pytest: changed characters, wrong key | Returns ("invalid", "", "") for any mismatch |
| FR-5: Expiry validation | pytest: expired timestamps | Returns ("expired", claim_id, decision) when now >= expires_at |
| FR-6: First click wins | pytest: two UPDATEs on same claim | First returns True, second returns False, status unchanged |
| G-1: Timing-safe comparison | Code review | hmac.compare_digest() is used |
| G-2: Race conditions | pytest: second UPDATE fails | Row count 0 on second call |
| G-3: Key never leaks | Manual: git check-ignore | data/approval.key is ignored |
| G-4: Safe failure | pytest: all invalid cases | No exceptions, clear error tuples |
| Integration | uv run approvals.py | List shows links, decide records once, second prints "already" |
| All modules | uv run pytest | All 11+12+7+7+11+11 tests pass |
| Linting | uv run check.py | All 8 checks pass |

