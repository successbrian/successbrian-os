# Pivot: GitHub Cache Harvest + Dedup-Timeout Fix — Aug 29, 2026 Evening

## The Dedup-Timeout Bug (Critical)

**Root cause:** `hn_comment_scouter_v3.py` preloads existing emails via:
```python
def load_existing_emails():
    cmd = PSQL + ["SELECT lower(email) FROM people.emails LIMIT 5000000;"]
```
This full-table SELECT on 5M+ rows **times out at 120s**, returning only ~1.6M of
~2.5M+ emails. The `existing_emails` set is incomplete, so `if email in existing_emails`
misses duplicates → duplicate person records get inserted.

**Symptom (this session):** 3 of 10 HN-scouter inserts were duplicates of emails
that already existed for other person_ids:
- `peter.lever@comvex.ai` (existed for 5 other persons)
- `leo.green@wirescreen.ai` (existed for 3 other persons)
- `stefan.akatyschew@anoritech.com` (existed for 3 other persons)

**Fix (mandatory for every insert path):** Use an **indexed per-candidate lookup**
inside the insert function instead of a pre-loaded set:
```python
# credit_scout_v3.insert() pattern (authoritative dedup):
out,_,rc = pg(f"SELECT 1 FROM people.emails WHERE lower(email)='{ee}' LIMIT 1;")
if out.strip():
    return None, 'exists'  # email already in DB — skip
```
This uses the `idx_emails_lower_email` / `idx_emails_email` index — sub-millisecond
per lookup, no timeout risk. **Patched into `hn_comment_scouter_v3.py` Aug 29.**

## Mandatory Post-Insert Cross-Email Dedup Check

Even with indexed lookup, always run this after every insert batch to catch any
duplicates that slipped through (e.g., if two different people share an email):
```sql
-- Any email appearing for >1 person_id = duplicate person record
SELECT email, count(*) FROM people.emails
GROUP BY email HAVING count(*) > 1
ORDER BY count(*) DESC LIMIT 10;
```
For the just-inserted batch:
```sql
SELECT e.email, count(p.id) as person_count
FROM people.emails e JOIN people.people p ON p.id=e.person_id
WHERE e.email IN ('...', ...)
GROUP BY e.email HAVING count(*) > 1;
```

## Source Status (Confirmed)

| Source | Status | Notes |
|--------|--------|-------|
| Reddit (smallbusiness, entrepreneur, businesscredit) | BLOCKED 403 | IP-level, all subreddits |
| Twitter v2 API | BLOCKED 401 | No bearer token |
| SearXNG / business forums | NOISE | Generic Wikipedia/CNBC results |
| HN Algolia comment phrases | WORKING, SATURATING | 7→4 yield drop in 2hrs (Aug 29) |
| **GitHub repo cache harvest** | **HIGHEST YIELD** | Zero-cost; 170 cached clones → 10 grade-3 |

## The GitHub Cache Harvest Pivot

**When:** HN comment-phrase yield drops below ~5 candidates per full run.

**What:** `credit_scout_followup_harvest.py [MAX]` auto-discovers cached git clones
in `/tmp/bizcredit_repos*`, reads `git log --all --format='%an <%ae>'` from each
(no re-cloning), and runs the full founder-grade pipeline (valid_email → bot/role
filter → name resolution → founder_grade >= 2).

**Why it works:** Banks #3–#51 left 170 cached repos (1.3M author lines). The
`insert()` in `credit_scout_v3.py` does indexed per-candidate dedup, so even a
partial cache yields clean net-new inserts. Surviving caches are the mega-repos
(zabbix 128K, checkmk 148K, wazuh 67K, asterisk 83K, nuxeo 124K) — richest
founder-grade pools.

**Aug 29 evening result:** `python3 credit_scout_followup_harvest.py 10` →
10 clean grade-3 prospects (all surnames-in-domain) in ~90s, 210 skipped-as-existing.

## Domain Filtering Additions (Aug 29)

Added to `SKIP_DOMAINS` in `hn_comment_scouter_v3.py`:
- `example.com` — protest/throwaway emails (e.g., `yourcompanysucksinmyopinion@example.com`)
- `github.com` — corporate employee emails posted in HN comments
- `gitlab.com` — same corporate-domain pattern

## HN-Handle-Derived Surnames (Aug 29)

The HN comment author's username leaks into the name when GitHub lookup fails:
- `everflow-hn@everflow.io` → "Everflow Hn" (HN-handle "hn" = not a surname)
- `inquire.hn@pm.me` → "Inquire Hn" (same)
- `jw-port-burner@proton.me` → "Jw Burner" (burner email)

**Fix:** `is_bad_name()` should reject surnames of length ≤ 2 that aren't
recognized common names (Hn, Jw, etc.). The v3 `parse_name_from_email` already
rejects single-char parts but doesn't catch 2-char surnames like "Hn".

## Aug 29 Evening Session Results

- Baseline: 8,167 credit-scout emails
- HN scouter run: 10 candidates → 3 kept (2 rejected, 1 deleted as dupes)
- GitHub cache harvest: 10 new grade-3 prospects inserted
- Final: 10 clean prospects, 0 duplicate person records, all status='new'

---

## Sep 3 Yield Data (Confirming GitHub Cache as Primary)

| Script | Prospects | Quality Issue |
|--------|-----------|---------------|
| credit_scout_hn.py (6 phrases) | 2 | clean |
| credit_scout_freshpass.py | 4 | 1 bad: `image-5@3x.png` |
| credit_scout_github_fresh_bizcredit.py | 2 | clean |
| credit_scout_followup_harvest.py | 20 | clean |

**GitHub cache harvest = 20/28 = 71% of all inserts this run.**

### Known bug in credit_scout_freshpass.py (devto source)
`devto` scan picks up image filenames from HTML `src` attributes.
`image-5@3x.png` was inserted as a valid email. Fix: add `.png`/`.jpg`/`.gif`/`.svg`/`.webp`/`.ico`
to `BAD_TLDS` in the devto email extraction path. Until fixed, clean after every run:
```sql
DELETE FROM people.emails WHERE email ~ '\.(png|jpg|gif|svg|webp|ico)$';
```

### HN phrase saturation accelerating
Sep 3: only 2/6 phrases returned hits. Aug 29: 7→4 per run.
Pivoting to GitHub cache harvest at <5 HN prospects is correct; Sep 3 confirms early pivot.
