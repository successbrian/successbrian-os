# Name Extraction Edge Case — (None, None) Guard

**When**: Extracting first/last names from Git commit author fields or email local parts via `parse_email_local()`.

**Symptom**: `parse_email_local()` returns `(None, None)` when the email local part does not match the `firstname.lastname` pattern — e.g., single-word locals (`victor`), locals with trailing digits (`tomjunker45`), or non-name tokens.

**Failure mode without guard**: Unpacking `fn, ln = fn_ln` inserts the literal string `"None"` as `first_name` into `people.people`, corrupting the DB and causing downstream enrichment failures.

**Guard — `extract_name_from_fn_ln()`**:

```python
def extract_name_from_fn_ln(fn_ln):
    """Ensure fn_ln is a valid (fn, ln) tuple, not (None, None)."""
    if fn_ln is None:
        return None
    if len(fn_ln) == 2 and fn_ln[0] is not None and fn_ln[1] is not None:
        return fn_ln
    return None
```

**Apply before insertion**:

```python
fn_ln = extract_name_from_fn_ln(fn_ln)
if fn_ln is None:
    continue  # skip this prospect — do NOT insert "None" as a name

fn, ln = fn_ln
pid = insert(cx, fn, ln, email, repo)
```

**Why this matters**: Without this guard, prospects with emails like `username45@gmail.com` or `victor@victech.co.ke` would insert `first_name='None'` into the DB, corrupting prospect records and breaking the enrichment pipeline. The guard ensures only legitimately-parsed names are inserted.

**Related clone scripts**: This guard should be added to all clone scripts (`scout_credit_clone*.py`) in the `people.people` insertion block, after `fn_ln = parse_email_local(email)` and before the `insert()` call.