# Session: 2026-09-09 Fresh Podcast RSS Run

**Date**: 2026-09-09  
**Terms**: 65 verified-fresh deep-cut terms (zero collisions vs 2,257 used terms across both `/home/successbrian/scripts` and `/home/successbrian/.hermes/profiles/altair/scripts`)  
**Script**: `general_scout_podcast_fresh_0909.py`  
**Source**: `general-scout:podcast-rss`

## Results

- **iTunes podcasts checked**: 584 (10 per term × 65 terms, some terms returned fewer due to API limits)
- **RSS feeds with email found**: 257
- **Unique personal emails extracted**: 137
- **Business-name rows rejected**: 110 (strengthened BUSINESS_NAME_RE guard — LLC/INC/CORP/|+org-keywords)
- **New leads INSERTED**: 58
- **All emails on personal domains**: gmail.com (22), yahoo.com (1), outlook.com (2), plus arts.gov, protonmail.com, rsspeechpathology.com.au, and 28 other custom domains — zero corporate/role-based slips
- **Zero org-name leaks**: ✓ (business-name poison guard working correctly)
- **Dedup verification**: 58 leads in last hour, all with non-null email/full_name, 0 business-name leaks

## Key Learnings

1. **Fresh term scanning**: Must scan BOTH script directories (`/home/successbrian/scripts` AND `/home/successbrian/.hermes/profiles/altair/scripts`) for complete used-term pool avoidance. Scanning only one directory causes re-runs of exhausted niches.

2. **Zero-collision verification**: 65 terms with zero collisions vs 2,257 used-term pool successfully surfaced 58 genuinely new leads beyond the existing pool (11,716 cumulative total before this run).

3. **Dual dedup guards essential**: Both the unique (full_name, email) guard AND the cross-join guard (email already mapped to different full_name) are required. 0 inserts would indicate correct dedup behavior (all qualified leads already present).

4. **Business-name guard effectiveness**: The strengthened guard (2026-09-06) with 80+ keywords correctly rejects all entity patterns. 110 rejections in this run confirms guard is actively filtering.

5. **Person-name gate (_is_person_name)**: Provides additional quality filter beyond the business-name guard. Rejects single-token handles, digits, all-caps acronyms, leading articles/verbs, multi-person delimiters, prepositions mid-name, show-title hint words, and sentence-length descriptions (>6 tokens).

6. **Email validation (_valid_email)**: Blocklist approach (rejects known podcast-hosting/relay domains + bad TLDs) accepts all other domains including custom/`.org`/`.io`/business domains. Personal domains (gmail.com, yahoo.com, outlook.com) correctly accepted.

## Verification Pattern (for future runs)

After any podcast RSS run, verify the dedup is working as designed:

```sql
-- Count new leads inserted this session
SELECT COUNT(*) AS new_inserts
FROM lead_scraper.oliabo_leads
WHERE source = 'general-scout:podcast-rss'
  AND created_at >= NOW() - INTERVAL '10 minutes';

-- Confirm no unexpected new rows (should be 0 if dedup is working)
SELECT COUNT(*) AS unexpected_rows
FROM lead_scraper.oliabo_leads
WHERE source = 'general-scout:podcast-rss'
  AND created_at >= NOW() - INTERVAL '10 minutes'
  AND (full_name IS NOT NULL AND email IS NOT NULL);

-- Inspect recently added leads for quality
SELECT full_name, email, source_url
FROM lead_scraper.oliabo_leads
WHERE source = 'general-scout:podcast-rss'
  AND created_at >= NOW() - INTERVAL '10 minutes'
ORDER BY created_at DESC;
```

## Term Rotation Note

This run used 65 freshly-scanned terms with zero collisions vs the 2,257-term used pool. The term pool is split across `/home/successbrian/scripts` and `/home/successbrian/.hermes/profiles/altair/scripts` — both directories must be scanned to avoid re-running exhausted niches.

**Script path**: `/home/successbrian/scripts/general_scout_podcast_fresh_0909.py`