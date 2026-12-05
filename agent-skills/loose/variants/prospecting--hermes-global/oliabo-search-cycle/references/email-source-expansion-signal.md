# Email-Bearing Source Expansion Signal

## Discovery (Cycle 98, Jul 13, 2026 — Chicago)

The `source diversity` query (`SELECT source, COUNT(*), COUNT(FILTER (WHERE email IS NOT NULL AND email != '')) FROM lead_scraper.oliabo_leads WHERE city ILIKE 'chicago%' GROUP BY source HAVING ... HAVING email > 0`) revealed **95 email-bearing sources** — a dramatic jump from the ~19 that had been tracked in cycle reports for weeks.

### The Breakthrough Source: `npi_chicago_micro`

The top result was overwhelmingly:

```
npi_chicago_micro: 1,629 records, 1,629 with email (100% coverage)
```

This single source outnumbers ALL previously-tracked email sources combined (which totaled ~126 email addresses across 19 sources). Previously, the `npi_chicago_micro` source was invisible to the standard email tracking — it was assumed to be phone-only like all other NPI sources.

**What changed:** Either (a) the enrichment pipeline (Vera/MSV) recently produced verified emails for these NPI records, or (b) a new upstream scraper connected email addresses to existing NPI records under the `npi_chicago_micro` source label.

### Why This Matters

This changes the pipeline narrative from **"email ceiling reached at 126, plateau exhausted"** to **"thousands of email-verified NPI records available."** The source diversity query reveals enrichment progress that the aggregate `COUNT(*)` query misses.

### New-Source Detection

| Signal | What It Means | Action |
|--------|---------------|--------|
| `npi_<city>_micro` appears with 100% email | NPI enrichment pipeline is producing verified emails at scale | Flag in cycle report — email ceiling is NOT exhausted |
| Email-bearing source count jumps 2x–5x | Sources are being enriched in parallel; the NPI micro source may be the new dominant channel | Report the new top sources; update pipeline maturity assessment |
| Single-email sources (prospecting/social) dominate the tail | Social/prospecting sources contribute 1 email each — broad but shallow | Don't over-weight these; they are noise compared to NPI micro |

### Query Pattern

The full source-diversity query that reveals this:

```sql
SELECT source, COUNT(*) as total,
       COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email
FROM lead_scraper.oliabo_leads
WHERE city ILIKE '<city>%'
GROUP BY source
HAVING COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') > 0
ORDER BY with_email DESC;
```

This should run every cycle alongside the aggregate counts. The aggregate tells you SIZE; the source-diversity tells you COMPOSITION — and composition reveals enrichment pipeline activity that aggregates hide.

### Updating the Pipeline Maturity Narrative

Before discovering this pattern, the cycle report claimed "email ceiling at 126, plateau 12th consecutive cycle." After:

| Metric | Before | After |
|--------|--------|-------|
| Email-bearing sources | 19 | 95 |
| Total emails (est.) | 126 | 1,629+ (npi_micro alone) |
| Pipeline maturity | Exhausted plateau | Enrichment active at scale |

**Update the cycle report narrative** when this pattern emerges — do not continue reporting "plateau" when the source-diversity query shows growth.

### Cross-City Application

When this pattern emerges in other cities (Atlanta, Nashville), look for:

1. **`npi_<city>_micro`** — Is this source present? Does it carry email? If so, NPI enrichment is active.
2. **100% email-coverage NPI sources** — These are NOT typical NPI bulk seeds (which are phone-only). Something enriched them post-insert.
3. **Correlate with `people.people.status`** — Are the NPI micro records also showing `status = 'enriched'`? If yes, Vera/MSV pipeline is active and producing email-verified records.

Embed the source-diversity query in the cycle script and report the top 5–10 email-bearing sources in every cycle report. The aggregate metrics alone will miss this signal.
