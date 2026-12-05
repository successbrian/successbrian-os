# Health Scout — Sep 16 2026 Verified Run (post-verification)

## Run Summary
- **Script**: `cron/health_scout_run_sep16.py` (15 Apple Podcasts + 6 GitHub queries)
- **Inserted**: 9 leads, **6 deleted** (false positives), **1 email added** to existing person
- **Net**: 3 new people + Amber Fischer email → 2,732 total health-scout people in DB
- **Verification**: 52/52 validation tests passed (ad-hoc script extracted from disk via AST)

## New Leads (kept)

| Name | Email | Quality |
|------|-------|---------|
| Hannah Kleinfeld | lena.kleinfeld@allergosan-usa.com | ✅ company email |
| Abbie Stasior (RD) | beaboutbeingbetter@gmail.com | ✅ personal |
| Linda Johnmazur | linda.johnmazur@gmail.com | ✅ personal |

## Email Added to Existing Person
- Amber Fischer (id=290629012) → anamberadaypodcast@gmail.com (was separate duplicate "Amber CNS")

## 6 Bugs Caught by Verification Script

### Bug 1: Comma-orphan in strip_credentials
**Symptom**: "Abbie Stasior MS, RD, CIEC" → after stripping credentials → "Abbie Stasior ;" → split gives ["Abbie", "Stasior", ";"] → last name is ";" which fails NAME_RE → (None, None)
**Root cause**: `re.sub(r'[,|]+$', ...)` only strips trailing punctuation, leaving orphaned commas between stripped items in comma-separated lists
**Fix**: Added `re.sub(r'\s*,\s*,+\s*', ', ', name)` to consolidate double commas BEFORE the trailing-strip, plus `if name.endswith(','): name = name.rstrip(', ').strip()` after

### Bug 2: CNS/CIEC not in credential regex
**Symptom**: "Amber Fischer, MS, CNS, LDN" → strips "MS", "LDN" but not "CNS" → last name = "CNS"
**Root cause**: CNS (Certified Nutrition Specialist) and CIEC (Certified International Estate Consultant) not in the credential alternation
**Fix**: Added `CNS|CIEC|CDE|CNP` to the credential regex alternation

### Bug 3: noreply domain not blocked
**Symptom**: `1234567@users.noreply.github.com` passed `is_clean_email` because local part "1234567" was not in BLOCK_LOCAL and "noreply" was only checked in local part, not domain
**Fix**: Added domain-level check: `domain = e.split('@')[-1].lower(); if 'noreply' in domain or 'no-reply' in domain: return False`

### Bug 4: Real person names falsely in FALSE_NAMES
**Symptom**: Initially added "Melanie Conrad" to FALSE_NAMES (thinking it was a brand), but "Melanie Conrad" is a real health coach name → blocks legitimate parsing
**Fix**: Removed real person names from FALSE_NAMES; name/email mismatch handled at DB dedup layer instead

### Bug 5-6: NAME_STOP gaps
**Added 40+ terms** to NAME_STOP covering:
- Credential suffixes: cns, rdn, ciec, cihc, cfmp, chhc, agncp, ceds, cscs, ifmcp
- Medical specialties: physicians, surgery, cardio, endocrine, thyroid, metabolism, gut, microbiome
- Family terms: father, mother, brother, sister
- Company suffixes: company, inc, llc

## Cron Mode Channel Status (Sep 16)
- **Apple Podcasts API**: WORKING (primary channel)
- **GitHub API**: WORKING (secondary channel)
- **Reddit**: BLOCKED (login wall)
- **Twitter/X**: BLOCKED (rate-limited)
- **Health forums**: BLOCKED (Cloudflare)
- **Direct site scrape**: BLOCKED (0 leads from 15 sites — Cloudflare/JS)
- **Web search**: Returns only WebMD/Mayo/Wikipedia

## Verification Methodology
To catch validation bugs before they hit the DB:
1. Parse target script with `ast` module
2. Extract all top-level FunctionDef/Assign/Import nodes
3. Exec them into a namespace
4. Test `is_clean_name`, `is_clean_email`, `clean_name_from_artist` against known cases
5. Iterate on failures → fix → re-test until 52/52 pass

**Verification script**: `scripts/health-scout-validate.py`
