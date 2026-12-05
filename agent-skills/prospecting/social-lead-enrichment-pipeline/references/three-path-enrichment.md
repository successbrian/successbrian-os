# Three-Path Enrichment Architecture

When enriching leads from any source (tracey_biller, MSV imports, etc.), classify each lead into one of three paths based on existing data:

## Path A — Has Email (highest ROI)
Lead has `primary_email` set. Full enrichment pipeline applies:

```
MSV (phone + alternate email lookup)
→ Holehe (check 120+ services for registration)
→ Maigret (social handle discovery from email username)
→ SearXNG (web search: name + city)
→ Social bios (bio text from discovered profiles)
→ Scoring (00-99)
```

## Path B — Phone Only (no email)
Lead has phone number(s) but no email. MSV is the primary email finder — it searches by name and returns emails from public records (confirmed working: found `proverbs31hawaii@gmail.com`, `jrpalcon@earthlink.net` etc.).

```
Step 1: MSV scraper (32 instances on Alpha + Zero via people_unified)
  → if email found → Path A
  → if no email → Step 2

Step 2: Reverse lookup (That's Them / Spokeo)
  → 1 req/min per machine (Alpha + Zero = 2/min)
  → HTTP 429 after ~6 requests from single IP in quick succession
  → if email found → Path A
  → if no email → score as phone-contactable lead

Step 3: Score (contactable by phone, no email)
```

## Path C — Neither
Lead has neither phone nor email. Needs MSV phone lookup first, then graduates to Path B.

```
MSV (phone lookup)
→ if phone found → Path B Step 2
→ if nothing found → score as cold lead
```

## Decision Matrix

| Lead has | Action | Expected yield |
|---|---|---|
| Email | Path A direct | Highest — full enrichment |
| Phone, no email | Path B (MSV first, reverse lookup fallback) | MSV finds email ~5-15% of the time |
| Neither | Path C (MSV phone lookup) | MSV finds phone ~82% of the time |
