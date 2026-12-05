# Aug 29 v2 Cycle — Additional Pitfalls

## Session: 38 repos checked, 12 cloned, 117 candidates → 31 after dedup → 10 selected & inserted (DB 1606→1616)

Runtime: ~203s. 6 bugs found during development; all fixed before successful insertion.

---

## 1. Tuple unpacking variable swap (CRITICAL)

**Symptom:** 0 valid names from 117 raw candidates across 12 successfully cloned repos.

**Root cause:** The `clone_repo()` function builds a dict as `authors[email] = name`, then returns `list(authors.items())`. The `.items()` method yields `(key, value)` tuples = `(email, name)`. The consumer loop unpacked as `for name, email in authors:` — silently swapping variables. The email string was passed to `parse_author_name()`, which splits on whitespace and finds <2 parts (emails are single tokens like `kris@nutty.land`), returning None for everything.

**Fix:** `for email, name in authors:` — always match the dict's key-first ordering.

**Verification:** After fix, zcash/zcash alone yielded 43 valid names from 60 raw authors.

---

## 2. Substring matching in PSEUDO_WORDS causes false positives

**Symptom:** After fixing the variable swap, STILL 0 valid names — every candidate filtered.

**Root cause:** `PSEUDO_WORDS` contained short tokens like `"ci"`, `"dex"`, `"bot"`, `"nft"`. The check `if pseudo in name_lower` matches substrings: `"ci" in "francisco"` → True. `"dex" in "index"` → True. Every real name containing these substrings was rejected as a "pseudonym".

**Fix:** Use word-boundary matching:
```python
name_words = set(name_lower.split())
for pseudo in PSEUDO_WORDS:
    if pseudo in name_words:      # exact word match only
        return None
    if ' ' in pseudo and pseudo in name_lower:
        return None                # multi-word pseudos still substring
```

---

## 3. PostgreSQL array literal syntax in dynamic SQL

**Symptom:** INSERT failed with `ERROR: syntax error at or near "{"`.

**Root cause:** Building tags as `tags_str = "{" + ",".join(f"'{t}'" for t in tags) + "}"` produces `{'crypto','defi-dev'}`. This is psql's *display format* for arrays, not valid SQL syntax in a string literal. PostgreSQL parses `{` as the start of a composite/row constructor and fails.

**Fix:** Use the SQL `ARRAY` constructor:
```python
tags_str = "ARRAY[" + ",".join(f"'{t}'" for t in tags) + "]"
```

**Note:** The existing `scripts/crypto_scout_process_leads.py` already uses correct `ARRAY[...]` syntax — this only bites ad-hoc scripts.

---

## 4. Bot/non-person email domain filtering

**Symptom:** Bot emails like `github-com@actioncaller.com` (GitHub Actions automation) passed regex validation and were selected as candidates.

**Fix:** Add a `BOT_DOMAINS` set and check in `is_email_valid()`:
```python
BOT_DOMAINS = {
    "actioncaller.com", "github.com", "users.noreply.github.com",
    "botbot.me", "noreply.com",
}
domain = email_lower.split('@')[-1]
for bot_dom in BOT_DOMAINS:
    if bot_dom in domain:
        return False
```

Note: `noreply.github.com` is already caught by the existing `noreply` substring check, but `actioncaller.com` and other bot domains are NOT — they look like legitimate business emails.

---

## 5. Pre-flight repo visibility check

**Symptom:** 26 of 38 target repos were private/404 (e.g., Solana ecosystem repos jupiter, raydium, orca — all moved to private orgs). Each failed clone hung ~5s before erroring.

**Fix:** Check HTTP status before cloning:
```python
def check_repo_public(repo):
    url = f"https://github.com/{repo}"
    result = subprocess.run(
        ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-m", "15",
         "-H", "User-Agent: crypto-scout/1.0", url],
        capture_output=True, text=True, timeout=20
    )
    return result.stdout.strip() == "200"
```
Saved ~2 minutes by skipping 26 private/404 repos upfront.

---

## 6. Name-level dedup within candidate set

**Symptom:** Same person selected twice with different emails — e.g., "Juan Ignacio Ubeira" appeared with both `@balancerlabs.dev` and `@balancer.finance`.

**Root cause:** Email-based dedup only catches the same email — not the same person with different emails.

**Fix:** After all other dedup, deduplicate by normalized name:
```python
seen_names = set()
for fn, ln, email, orig in final:
    name_key = norm(f"{fn} {ln}")
    if name_key in seen_names:
        continue
    seen_names.add(name_key)
    deduped.append((fn, ln, email, orig))
```
Keep the first occurrence (alphabetical sampling + ProtonMail priority already applied above this step).
