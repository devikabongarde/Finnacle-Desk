# Requirement Verification Questions: Module 5

## Question 1: HMAC signature format
The signature needs to be HMAC-SHA256 as 64 hexadecimal characters. Should I use `hmac.new(key, payload, hashlib.sha256).hexdigest()`?

**Options:**
- A. Yes, `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()` ✓ recommended
- B. Use `.digest()` instead of `.hexdigest()` (returns bytes, not hex)
- C. Use a different hash algorithm
- D. Other (please describe)

**Reason:** The test expects 64 lowercase hex characters (32 bytes = 64 hex chars). `hexdigest()` gives that format directly. The payload needs encoding to bytes.

[Answer]:

---

## Question 2: Token validation order
When checking a token in `check_token()`, should I validate the form first (regex), then the signature, then the expiry?

**Options:**
- A. Yes, check form first, then signature, then expiry ✓ recommended
- B. Check signature first (expensive operation on invalid input)
- C. Check expiry first (might leak timing information)
- D. Other (please describe)

**Reason:** Fail fast on obvious format errors before doing expensive crypto. The test `test_a_badly_formed_token_is_refused` expects "invalid" even before signature checking.

[Answer]:

---

## Question 3: Expired token return value
When a token is expired, should I return the claim_id and decision even though outcome is "expired"?

**Options:**
- A. Yes, return ("expired", claim_id, decision) ✓ recommended
- B. No, return ("expired", "", "") like invalid tokens
- C. Other (please describe)

**Reason:** The test `test_an_expired_link_is_refused` checks `check_token(token, KEY, NOW) == ("expired", "EXP-0035", "reject")`, expecting the claim_id and decision even when expired.

[Answer]:

---

## Question 4: Timing-safe comparison
Should I use `hmac.compare_digest()` to compare the computed signature against the token's signature?

**Options:**
- A. Yes, `hmac.compare_digest(computed_sig, token_sig)` ✓ recommended
- B. Use `computed_sig == token_sig` (reveals timing information)
- C. Use a custom comparison loop
- D. Other (please describe)

**Reason:** The rule explicitly says "compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right." This prevents timing attacks.

[Answer]:

---

## Question 5: Database UPDATE row count
In `record_decision()`, should I check the cursor's `rowcount` attribute after the UPDATE to determine if this was the first click?

**Options:**
- A. Yes, `cursor.rowcount == 1` means first click, `0` means already decided ✓ recommended
- B. Do a SELECT first, then UPDATE
- C. Use RETURNING clause
- D. Other (please describe)

**Reason:** The rule says "its row count says whether this click was first" and "Don't read the status first and then write: two clicks at the same moment could both pass the read." The `rowcount` attribute gives this directly.

[Answer]:

---

## Assumptions

1. **Token form validation**: A valid token must match the pattern `EXP-\d+\.(approve|reject)\.\d+\.[0-9a-f]{64}` - claim ID starting with EXP-, decision is "approve" or "reject", expiry is digits, signature is 64 lowercase hex chars.

2. **Expiry comparison**: A token expires when `now >= expires_at` (at the expiry second, it's already expired).

3. **Empty/whitespace tokens**: Any empty, None, or badly-formed token returns `("invalid", "", "")`.

4. **Payload construction**: For signing, the payload is `f"{claim_id}.{decision}.{expires_at}"` (the first three parts joined with dots).

5. **Decision values**: Only "approved" or "rejected" are valid new_status values in `record_decision()`. The function doesn't validate this—`approvals.py` guarantees it.

6. **Database connection**: `record_decision()` receives an open connection. It doesn't close it and doesn't commit. It only executes one UPDATE statement.

7. **UTF-8 encoding**: The payload is encoded as UTF-8 bytes for HMAC.

