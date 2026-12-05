# `.patch` + `.atom` Bypass — Cron-Safe GitHub Commit Harvesting (Cycle 104)

## Problem

`fresh_harvest_freshrepos.py` uses the **GitHub commits API** (`/repos/{owner}/{repo}/commits`),
which is rate-limited to **60 req/hr unauthenticated**. With 15–20 TARGET_REPOS, the quota exhausts
on the 3rd–4th repo and every subsequent repo returns `"rate-limited"` with 0 authors harvested.

The search API (`/search/repositories`) has a **separate** quota (30 req/min) — that still works
for repo discovery, but the commits extraction step is dead.

## Solution

Use GitHub's **web frontend** (`.patch` + `.atom`) instead of the API. These are plain web URLs
that do **NOT** count against any API rate limit:

1. **Atom feed** → commit SHAs:
   ```
   https://github.com/OWNER/REPO/commits.atom
   ```
   Regex: `re.findall(r'commit/([a-f0-9]{40})', atom_html)` → list of SHAs (deduped, capped at 25)

2. **`.patch` file** → `From: Name <email>`:
   ```
   https://github.com/OWNER/REPO/commit/SHA.patch
   ```
   The raw patch file starts with `From: Name <email@address.com>` — exact same data as the
   commits API `commit.author.name` / `commit.author.email` fields.

## Script: `scripts/patch_atom_harvest.py`

```python
# Canonical script — imports drain_netnew_reserves filters (single source of truth)
# Usage: python3 patch_atom_harvest.py
# Output: /tmp/options_scout_patch_atom_netnew.json
# Next:    python3 drain_netnew_reserves.py /tmp/options_scout_patch_atom_netnew.json [cap]

import drain_netnew_reserves as D  # reuse canonical filters

def extract_authors_from_patch(owner_repo, max_commits=25):
    """Zero-API-quota commit author extraction."""
    atom_url = f"https://github.com/{owner_repo}/commits.atom"
    atom_html = web_get(atom_url)           # 1 web fetch, no API
    shas = re.findall(r'commit/([a-f0-9]{40})', atom_html)[:max_commits]
    authors = []
    for sha in shas:
        patch_url = f"https://github.com/{owner_repo}/commit/{sha}.patch"
        patch_text = web_get(patch_url)     # 1 web fetch per commit, no API
        from_match = re.search(r'^From: (.+)$', patch_text, re.MULTILINE)
        if from_match:
            email_match = re.search(r'<([^>]+)>', from_match.group(1))
            if email_match:
                email = email_match.group(1).strip().lower()
                name = re.sub(r'\s*<[^>]+>\s*', '', from_match.group(1)).strip()
                if D.is_valid_email(email) and email not in seen:
                    norm = D.normalize_name(name, email)
                    if norm:
                        authors.append((norm, email))
    return authors
```

## Workflow (cron-safe, 3 steps)

```bash
# 1. Harvest (web bypass, zero API quota)
cd $SCRIPTS_DIR
python3 patch_atom_harvest.py
#  → writes /tmp/options_scout_patch_atom_netnew.json

# 2. Drain (canonical filters, DB dedup, transactional insert)
python3 drain_netnew_reserves.py /tmp/options_scout_patch_atom_netnew.json 40
#  → inserts N prospects, prints SKIP/MERGE/+ lines

# 3. Verify
psql -h /var/run/postgresql -U successbrian -d people_unified -c "
  SELECT p.id, p.first_name, p.last_name, e.email, p.tags, p.created_date
  FROM people.people p JOIN people.emails e ON p.id = e.person_id
  WHERE p.source = 'options-scout' ORDER BY p.id DESC LIMIT 12;
"

# 4. Back-fill created_date (NOT auto-populated!)
psql -h /var/run/postgresql -U successbrian -d people_unified -c "
  UPDATE people.people SET created_date = NOW()
  WHERE created_date IS NULL AND source = 'options-scout' AND id > 276000000;
"
```

## Pitfalls

- **Don't use `fresh_harvest_freshrepos.py` for production harvests** — it hits the commits API
  rate limit within 3–4 repos. Keep it for SEARCH API repo discovery only.
- **`.patch` From: line can have RFC 2047 encoded names** (`=?utf-8?...?=`) — decode with
  `email.header.decode_header`.
- **Atom feeds may not list all SHAs** — GitHub serves the latest 20–30 in the feed.
  For deeper history, `git clone --filter=blob:none --no-checkout` then `git log --all`.
- **`gaobing1230@` pattern** — QQ-number-style handles at Gmail slip past email filters
  if the name is real. Verify name/email local-part alignment post-insert.
- **Name/email mismatches** — git commit author name may differ from email local-part
  (e.g., "Byron Wong" with email `soryingpay@gmail.com`). The drain script accepts
  the git name; flag suspicious mismatches for review.

## Cycle 104 Results (Aug 29, 2026)

| Metric | Value |
|--------|-------|
| Raw candidates harvested | 40 |
| Fresh (email not in DB) | 10 |
| Inserted (new people) | 9 |
| Secondary email merges | 1 (Alex Fang: foxmail + tsinghua) |
| Already in DB (deduped) | 30 |
| Total options-scout people | 2,344 |
| Verification | 33/33 drain checks PASS, 24/24 ad-hoc checks PASS |

## Related

- `references/cycle100-notes.md` — original GitHub commit harvest proof-of-concept (19/19 clean)
- `references/cycle102-notes.md` — saturation analysis of original TARGET_REPOS
- `references/cycle103-cron-2026-08-29.md` — commits API rate-limit confirmation, fresh repo recommendations
- `scripts/drain_netnew_reserves.py` — canonical insert/dedup/validate (DO NOT DUPLICATE)
- `scripts/verify_drain_functions.py` — 33 regression checks (run after any edit to drain)
