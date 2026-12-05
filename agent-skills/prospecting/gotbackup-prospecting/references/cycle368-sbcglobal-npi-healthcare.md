# Cycle #368 — SBCGlobal Legacy Tier + NPI Healthcare Vein

Opened 2026-08-13 (1,862 total leads, #3480–#3489). Two durable discoveries:

## 1. `oliabo_leads` has grown ~80× — stale counts everywhere

Prior notes said "4,911 total / ~200 named wellness". Actual live state:

| Metric | Value |
|--------|-------|
| `lead_scraper.oliabo_leads` total rows | 393,485 |
| `status = 'new'` | 376,992 |
| Distinct statuses | 33 (new/invited/suspect/pending/contactable/…) |

Do NOT trust the "~200 named / 309 email-bearing" framing from cycles #357–#361. The pool is now dominated by CSLB contractors, NPI healthcare professionals, notary publics, and residents.

## 2. The NPI Healthcare + Legacy Provider double signal (highest-value vein)

`notes ILIKE '%NPI%'` marks real healthcare providers (NPI = National Provider Identifier). Crossing that with a legacy email domain yields "healthcare professional + 20yr tenure" — the same combo that made MSN NP #3476 the best lead in pipeline history.

### Exact query patterns

```sql
-- All NPI-tagged providers on legacy domains (the gold vein)
SELECT id, full_name, email, location_city, location_state, notes
FROM lead_scraper.oliabo_leads
WHERE status='new'
  AND notes ILIKE '%NPI%'
  AND (lower(email) LIKE '%@sbcglobal.net'
    OR lower(email) LIKE '%@bellsouth.net'
    OR lower(email) LIKE '%@msn.com'
    OR lower(email) LIKE '%@aol.com')
ORDER BY id;
```

The `notes` field encodes profession + city, e.g.:
`NPI Psychologist, Clinical provider in ATLANTA, GA - wellness/health | Email from TX Notary Public Commissions (Socrata).`

Parse profession with `regexp_replace(notes, 'NPI ([^,]+).*', '\1')`.

### Live legacy-provider counts (status='new', case-insensitive)

```sql
SELECT split_part(lower(email),'@',2) AS dom, count(*)
FROM lead_scraper.oliabo_leads
WHERE status='new' AND email LIKE '%@%.%'
  AND lower(email) LIKE ANY (ARRAY['%@sbcglobal.net','%@bellsouth.net','%@att.net','%@earthlink.net','%@prodigy.net','%@netzero.net'])
GROUP BY dom ORDER BY count(*) DESC;
```

As of #368: SBCGlobal 344, ATT 292, BellSouth 136, EarthLink 18, Prodigy 9, NetZero 4. Also MSN 152, AOL 664, live.com 164.

**IMPORTANT:** use `lower(email)` — the table has mixed-case duplicates (`GMAIL.COM` vs `gmail.com` counted separately by naive `split_part`).

## 3. Korean NPI-pool vein (distinct from the depleted MLM pool)

The MLM-pool `Park/Lee/Kang/Han/Song/Oh` block is confirmed depleted, but the **NPI healthcare pool** has its own Korean-surname leads (e.g. Sung Kim = Optometrist, Charles Lee = Pharmacist). When mining Korean surnames, query BOTH pools and note which one a lead came from — do not lump them into the MLM Korean-cluster count (which is 22/47 as of #368).

```sql
-- Korean surname + NPI (new vein, NOT the MLM pool)
SELECT id, full_name, email, location_city, notes
FROM lead_scraper.oliabo_leads
WHERE status='new' AND notes ILIKE '%NPI%'
  AND full_name ~* '(^| )(Kim|Chang|Jung|Choi|Lee|Park) ';
```

## 4. File-format drift (insertion anchor note)

The `||||||| N |` master-list entries were last written through cycle #366. Cycle #367 and #368 append leads ONLY inside the `## CYCLE #XXX DEPLOYMENT` markdown table (`| N | **Name** | … |`). The skill's old "insert after the last 6-pipe entry" anchor no longer matches the tail of the file. The safe, current pattern:

1. `cp leads-found.md leads-found.md.bak.before_cycleNNN`
2. `patch()` the two header lines (`> **Last updated:**` and `> **Total leads in this list:**`)
3. `cat >> leads-found.md << 'GBEOF' … GBEOF` (quoted heredoc = no expansion) to append the whole `## CYCLE #NNN DEPLOYMENT` section + `---`.

## 5. Next-cycle targets (#369+)

1. SBCGlobal NPI professionals — ~14 verified remain (Social Workers, more NPs/PTs, Massage Therapist).
2. **BellSouth tier** (136) — sister legacy broadband provider, unopened.
3. Korean MLM Kim (10) / Chang (9) / Jung (~4) resume.
4. Full NPI pool across all legacy providers (MSN/AOL/SBCGlobal/BellSouth).
5. AOL professionals (664 — largest single legacy pool).
6. EarthLink/Prodigy/NetZero dial-up era (31 combined).
