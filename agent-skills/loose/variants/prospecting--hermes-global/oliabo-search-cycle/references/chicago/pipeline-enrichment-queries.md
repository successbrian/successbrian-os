# Pipeline Enrichment Query Patterns — Chicago

> Reference documenting which SQL queries produce consistent, comparable pipeline
> health metrics across scout cycles. Added after Cy98 enrichment query
> discrepancy (7.3% vs 61% depending on query shape).

## The Problem

Different enrichment queries return wildly different "meaningful" percentages
for the same pipeline, making cycle-to-cycle comparison impossible.

| Query Method | Cy97 Result | Cy98 Result |
|-------------|-------------|-------------|
| Status-based (specific enrichment status column) | 7,291 / 100K (7.3%) | N/A |
| Broad OR check (`lead_score IS NOT NULL OR EXISTS people.emails`) | N/A | 221,591 / 362,693 (61%) |

The broad query catches people with ANY email address in `people.emails`,
even if they have zero enrichment metadata, zero lead_score, and no
source attribution. The status-based query only counts people with explicit
enrichment status markers.

## Canonical Enrichment Query (Status-Based)

This is the query used by prior cycles (Cy91–Cy97) for consistent metrics:

```sql
-- Single tier (fast, index-friendly):
SELECT COUNT(*)
FROM people.people p
JOIN people.pipelines pl ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_chicago'
  AND p.lead_score IS NOT NULL
  AND p.lead_score >= 40;
```

This counts pipeline people with a meaningful lead_score (≥ 40), which
implies they've passed through enrichment.

## Total Pipeline Sample

```sql
-- Total unique people in the pipeline (for denominator):
SELECT COUNT(DISTINCT pl.person_id)
FROM people.pipelines pl
WHERE pl.pipeline = 'oliabo_chicago';
```

Use this as the denominator to compute enrichment %.

## Email Coverage Query

Email coverage (not enrichment) — how many pipeline people have a verified
email address:

```sql
SELECT COUNT(DISTINCT e.person_id)
FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_chicago';
```

This is distinct from enrichment. A person can have email without enrichment
score, or enrichment score without email.

## Sent-Email Tracking (the "sent" metric)

The Chicago cycle reports use a "sent" metric (e.g. 86,775). This is the total
number of **tracking events** (all types: sends, opens, clicks, bounces) across
the pipeline — NOT unique recipients.

**Correct query (avoids the `recipient_email` column bug):**

```sql
SELECT COUNT(*)
FROM people.email_tracking t
JOIN people.pipelines p ON p.person_id = t.person_id
WHERE p.pipeline = 'oliabo_chicago';
```

**To get unique recipients instead:**

```sql
SELECT COUNT(DISTINCT em.email)
FROM people.email_tracking t
JOIN people.emails em ON em.id = t.email_id
JOIN people.pipelines p ON p.person_id = t.person_id
WHERE p.pipeline = 'oliabo_chicago';
```

**⚠️ Pitfall:** `people.email_tracking` has NO `recipient` or `recipient_email`
column. The column is `email_id` (FK to `people.emails.id`). Writing
`COUNT(DISTINCT e.recipient_email)` returns `ERROR: column not found`.
See `references/email-tracking-schema.md` for the full table schema.

## When to Use Which

| Metric | Query | Purpose |
|--------|-------|---------|
| Enrichment % | `lead_score >= 40` join | Pipeline readiness — how many have been processed |
| Email coverage % | `emails` join | Send-engine readiness — who can be contacted |
| Pipeline total | `pipelines` COUNT | Total inventory |
| Sent events | `email_tracking` COUNT | Total engagement volume (all event types) |
| Broad "meaningful" | OR of enrichment + email | Quick upper-bound estimate (inflated) |

## Why the Broad Query Overcounts

The `people.pipelines` table for Chicago (363K+) is bulk-seeded from
`people.people` by geography. Most entries have:

- **lead_score = NULL** (never enriched)
- **existing email in people.emails** (scraped from public sources before seeding)

So `lead_score IS NOT NULL OR EXISTS(emails)` catches virtually everyone
with a public email address — which is most of the 363K — producing the
misleadingly high 61% figure.

The status-based query (`lead_score >= 40`) is the correct metric for
"pipeline is enriched and ready for sending."
