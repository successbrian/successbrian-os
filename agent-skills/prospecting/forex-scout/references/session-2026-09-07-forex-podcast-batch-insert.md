# Sep 7, 2026 Forex Podcast RSS + Batch Insert Session

## Session Overview
Show HN yielded 0 net-new prospects (DB current). Pivoted to podcast RSS prospecting across 14 search terms. Used batch DO block for atomic insertion of 10 prospects. Identified search term relevance pitfall.

## Source Results

| Source | Result | Reason |
|--------|--------|--------|
| Show HN | 0 net-new | DB current — all clean emails already present |
| Reddit r/Forex | BLOCKED | Cloudflare JS challenge (403) |
| Twitter/X | BLOCKED | 401/login wall |
| YouTube | SKIPPED | Web scraping broken; API quota-exhausted |
| Podcast RSS | 10 net-new | 14 search terms run, batch DO block insert |

## Podcast RSS Search Term Yield (Sep 7, 2026)

| Term | Prospects | DNS-resolved | Net-new after dedup |
|------|-----------|--------------|---------------------|
| mt4 trading | 12 | 12 | 0 |
| forex strategy | 12 | 12 | 1 |
| fx trading | 1 | 1 | 1 |
| currency trading | 3 | 2 | 0 |
| trading psychology | 4 | 4 | 0 |
| the trading channel | 9 | 7 | 0 |
| swing trading | 2 | 2 | 1 |
| forex analysis | 1 | 1 | 0 |
| fx analysis | 4 | 4 | 0 |
| elliot wave | 12 | 12 | 0 |
| scalping bot | 9 | 9 | 2 |
| hedging fx | 11 | 11 | 0 |
| forex trader | 4 | 4 | 1 |
| algorithmic trading | 2 | 2 | 0 |
| carry trade | 11 | 11 | 1 |
| ichimoku | 1 | 1 | 1 |
| forex education | 5 | 5 | 0 |
| forex news | 2 | 2 | 0 |
| metatrader | 1 | 1 | 0 |
| crypto trader | 1 | 1 | 1 |
| stock trader | 3 | 3 | 1 |
| trading strategy github | 7 | 6 | 0 |
| forex mentor | 13 | 13 | 0 |
| gold ea | 12 | 12 | 0 |
| order block | 3 | 3 | 0 |
| tradingview | 0 | 0 | 0 |
| scalper | 0 | 0 | 0 |
| forex signals | 0 | 0 | 0 |

**Net-new inserted: 10** (Alejandro Valseca, Mridula Anand, Julia La Roche, Michael Zuber, Alexander Ophey, Alvaro Díez, Paul Barnhurst, Kiays Khalil, Jacob Canfield, Benoist Rousseau)

## Off-Topic Term Pitfall

Several search terms returned podcasts with no actual forex/trading content:
- **`forex mentor`** → 13 results, all off-topic (X-Men podcasts, animation, books)
- **`gold ea`** → 12 results, mostly gaming/technology (PlayStation, video games)
- **`tradingview`** → 0 results
- **`scalper`** → 0 results

**Root cause:** Apple Podcasts search matches on feed metadata/title keywords without validating content relevance. The word "forex" appears in some feed descriptions for SEO, but the actual podcast content is unrelated.

**Fix applied:** Added pitfall to SKILL.md with confirmed productive vs unproductive terms.

## Batch DO Block Verification

Inserted 10 prospects atomically using the batch DO block pattern:
- All `primary_email` fields populated inline
- All `created_date = NOW()` set inline
- Tags `['forex','trading']`
- Idempotent: re-run correctly skips existing names/emails
- No sequence races

## Commands Used

```bash
# Verify Show HN fix
cd /home/successbrian/.hermes/profiles/altair/skills/prospecting/forex-scout/scripts && python3 verify_show_hn_fix.py

# Run podcast RSS prospecting (multiple terms)
cd /home/successbrian/.hermes/profiles/altair/skills/ai-prospecting/scripts && python3 podcast_email_scout.py "mt4 trading" 20

# Cross-term dedup pre-check
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c \
  "SELECT email FROM people.emails WHERE lower(email) = ANY(ARRAY[...]);"

# Batch insert 10 prospects
psql -h /var/run/postgresql -U successbrian -d people_unified <<'EOF'
DO $$
DECLARE
    pid INTEGER;
    leads TEXT[][] := ARRAY[...];
    i INTEGER;
BEGIN
    FOR i IN 1..array_length(leads, 1) LOOP
        SELECT id INTO pid FROM people.people
        WHERE first_name = leads[i][1] AND last_name = leads[i][2] AND source = 'forex-scout'
        LIMIT 1;
        IF pid IS NULL THEN
            INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email, created_date)
            VALUES (leads[i][1], leads[i][2], 'forex-scout', ARRAY['forex','trading'], 'new', leads[i][3], NOW())
            RETURNING id INTO pid;
        END IF;
        INSERT INTO people.emails (person_id, email, source)
        VALUES (pid, leads[i][3], 'forex-scout') ON CONFLICT DO NOTHING;
    END LOOP;
END $$;
EOF
```

## Outcome
- 10 new forex-scout prospects inserted (IDs 288761508–288761517)
- Batch DO block verified as production-ready for bulk inserts
- Podcast RSS term relevance pitfall documented
- Show HN confirmed DB-current (0 net-new = healthy system, not source failure)
