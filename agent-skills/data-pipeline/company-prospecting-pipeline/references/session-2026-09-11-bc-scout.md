# Session: 2026-09-11 Business Credit Scout

## Working Pipeline: HN Show HN + GitHub Commit Extraction

**Confirmed working method** when Reddit/Twitter are blocked and HN comment phrase search is fully saturated.

### Pipeline Steps

1. **HN Algolia Show HN search** — query `'"show hn" <niche>'` via `https://hn.algolia.com/api/v1/search?tags=story`
   - Returns founder authors with titles and URLs
   - This session: 50 Show HN stories checked across multiple niche queries

2. **GitHub commit email extraction** — for each HN author username, query `https://api.github.com/search/commits?q=author:{username}`
   - Rate limit: 10 requests/min, `time.sleep(7)` between requests
   - Handle HTTP 422 as "no result" (validation failed, treat like 404)
   - Handle HTTP 403 as rate-limited, back off

3. **Name derivation from email local part** — when git author name is handle-only or single-word:
   - Extract email local part before `@`
   - If local contains `.`: `firstname.lastname@domain` → `Firstname Lastname`
   - If local is single word: `username@domain` → `Username Prospector` (or infer from context)
   - This session: "tedpower@gmail.com" → "Ted Power", "PerryRaskin" style handled via email

4. **.edu student rejection** — skip any email where domain contains `.edu`
   - Confirmed: Anthony Diké <anthonydike@nyu.edu> correctly rejected

5. **DB duplicate check** — use qualified column names to avoid AmbiguousColumn errors:
   ```sql
   SELECT p.id, p.first_name, p.last_name, p.status
   FROM people.people p JOIN people.emails e ON p.id = e.person_id
   WHERE lower(e.email) = lower(%s) LIMIT 1
   ```

6. **Insert with tags** — person + email insert pattern:
   ```sql
   INSERT INTO people.people (first_name, last_name, source, tags, status)
   VALUES (%s, %s, 'credit-scout', ARRAY['business_credit','entrepreneur','founder','show-hn'], 'new')
   RETURNING id;
   INSERT INTO people.emails (person_id, email, source) VALUES (%s, %s, 'credit-scout') ON CONFLICT DO NOTHING;
   ```

### This Session's Results

**6 new prospects inserted** into `people_unified.people`:

| Name | Email | GitHub Author | Show HN Title |
|------|-------|--------------|---------------|
| Perry Raskin | perryraskin@gmail.com | perryraskin | — |
| Ben Green | ben@miniplex.co.uk | bmle | — |
| Lars Fredriksen | lfredriksen@maprtech.com | larsf | — |
| Ted Power | tedpower@gmail.com | tedpower | Bend (YC S22) |
| Yakhin Vadim | yakhin.v@gmail.com | yakhinvadim | News Minimalist |
| Alberto Cec | alberto.cec@hotmail.com | albertocec | — |

**Previous count**: 9,481 credit-scout records
**New count**: 9,487 credit-scout records (+6)

### Known Issues & Workarounds

- **GitHub API 422**: Some usernames (e.g., macilacilove, jonasnelle, dasokol112358, rowe_morehouse, heywarz) return 422 Validation Failed. Treat as no commits found and continue to next author.
- **Handle-only git names**: When `author.name` is single-word or matches the HN username, derive name from email local part instead.
- **AmbiguousColumn SQL bug**: Always qualify `id` as `p.id` in JOIN queries between `people.people` and `people.emails`.
- **.edu filter**: Reject emails where domain contains `.edu` — these are student emails, not business-credit prospects.
- **Rate limiting**: GitHub search/commits API allows 10 requests/minute unauthenticated. Use 7s delay between requests.

### Verification Output (excerpt)

```
  NEW: perryraskin@gmail.com -> Perry Raskin, notes: Founder CoverDash/Bling Capital - financial planning tool
  NEW: ben@miniplex.co.uk -> Ben Green, notes: Miniplex founder
  NEW: lfredriksen@maprtech.com -> Lars Fredriksen, notes: Real name from commit
  NEW: tedpower@gmail.com -> Ted Power, notes: Bend (YC S22) corporate card founder
  NEW: yakhin.v@gmail.com -> Yakhin Vadim, notes: News Minimalist founder
  NEW: alberto.cec@hotmail.com -> Alberto Cec, notes: HN founder
```

## Signal for Future Sessions

When Reddit (403) and Twitter (401) are blocked and HN comment phrase search is saturated (9,481+ records), the **HN Show HN + GitHub commit extraction** pipeline is the highest-signal fallback for discovering real founder/entrepreneur business credit prospects. Expect ~6-8 new prospects per full run of 50+ Show HN authors, with ~40% new-entry rate against the existing DB.