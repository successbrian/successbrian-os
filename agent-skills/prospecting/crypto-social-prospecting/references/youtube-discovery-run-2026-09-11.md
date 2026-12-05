# Fresh-query YouTube discovery — Sep 11, 2026

## Why this run mattered

The historical known-channel list produced mostly duplicates. A fresh YouTube search pass found six net-new, contactable crypto prospects without relying on Reddit or Twitter/X.

## Reusable workflow

1. Run several narrow `yt-dlp --flat-playlist --dump-json "ytsearch25:<query>"` searches. Useful query families:
   - `bitcoin crypto investor email`
   - `ethereum crypto investor email`
   - `defi crypto educator email`
   - `crypto trading channel contact`
   - `blockchain investor YouTube email`
   - `blockchain YouTube business email`
2. Deduplicate by channel ID across all queries.
3. Fetch `https://www.youtube.com/channel/<channel_id>/about` and parse the initial HTML description.
4. Require both:
   - explicit crypto relevance (Bitcoin, Ethereum, DeFi, blockchain, Web3, crypto investing, or closely related market education); and
   - a public email address.
5. Prefer a real name stated in the description. A channel title alone is not proof of a person's legal name.
6. Before writing, check the entire DB for `lower(email)` and check the name pair. Do not attach a new email to an existing same-name row without stronger identity evidence.
7. Insert people and emails transactionally, capture `RETURNING` IDs, then re-query the joined rows.

## Verified inserts from this run

| Person | Email | Person ID | Public evidence |
|---|---|---:|---|
| Usman Hussain | `almakkahtech786@gmail.com` | 290547900 | AL MAKKAH TECH BUSINESS HUB description names Usman Hussain and discusses crypto/technical analysis |
| Dinesh Kirola | `business@stockburner.in` | 290547901 | Stock Burner channel description names Dinesh Kirola and covers market/crypto analysis |
| Kyle Chassé | `media@kylechasse.com` | 290547902 | Description says “I'm Kyle Chassé” and identifies crypto/Bitcoin investing and venture activity |
| Scott Melker | `info@thewolfofallstreets.io` | 290547903 | Channel description identifies host Scott Melker and crypto/macro/trading focus |
| Baxter Persse | `ecombaxter@gmail.com` | 290547904 | Channel identity/description and public email; crypto trading and technical-analysis focus |
| Pankaj Tanwar | `mailatbei@gmail.com` | 290547905 | Bitcoin Expert India channel identity/description and public email |

All six were inserted with `source='crypto-scout'`, `tags=ARRAY['crypto']`, and `status='new'`; each email was inserted with `source='crypto-scout'`.

## Transactional insert pattern

```sql
WITH candidates(first_name,last_name,email) AS (
  VALUES
    ('Usman','Hussain','almakkahtech786@gmail.com'),
    ('Dinesh','Kirola','business@stockburner.in'),
    ('Kyle','Chassé','media@kylechasse.com'),
    ('Scott','Melker','info@thewolfofallstreets.io'),
    ('Baxter','Persse','ecombaxter@gmail.com'),
    ('Pankaj','Tanwar','mailatbei@gmail.com')
),
inserted AS (
  INSERT INTO people.people (first_name,last_name,source,tags,status)
  SELECT c.first_name,c.last_name,'crypto-scout',ARRAY['crypto']::text[],'new'
  FROM candidates c
  WHERE NOT EXISTS (
    SELECT 1 FROM people.emails e WHERE lower(e.email)=lower(c.email)
  )
  AND NOT EXISTS (
    SELECT 1 FROM people.people p
    WHERE lower(p.first_name)=lower(c.first_name)
      AND lower(p.last_name)=lower(c.last_name)
  )
  RETURNING id,first_name,last_name
)
INSERT INTO people.emails (person_id,email,source)
SELECT i.id,c.email,'crypto-scout'
FROM inserted i
JOIN candidates c
  ON c.first_name=i.first_name
 AND c.last_name=i.last_name
RETURNING person_id,email,source;
```

## Verification queries

```sql
SELECT p.id,p.first_name,p.last_name,p.source,p.tags,p.status,e.email,e.source
FROM people.people p
JOIN people.emails e ON e.person_id=p.id
WHERE p.id BETWEEN 290547900 AND 290547905
ORDER BY p.id;

SELECT lower(email),count(*)
FROM people.emails
WHERE lower(email) IN (
  'almakkahtech786@gmail.com',
  'business@stockburner.in',
  'media@kylechasse.com',
  'info@thewolfofallstreets.io',
  'ecombaxter@gmail.com',
  'mailatbei@gmail.com'
)
GROUP BY lower(email)
ORDER BY lower(email);
```

Expected result: six joined people/email rows and exactly one occurrence of each email.

## Lessons

- Fresh search queries are worth running even when the historical channel list is saturated.
- YouTube descriptions can expose both names and emails; do not assume names must come from GitHub.
- The DB has many same-name rows from unrelated sources. Name-only matching is unsafe; use email-level dedup and require stronger identity evidence before linking.
- Reddit and Twitter/X yielded no usable new contacts in this run. Do not loop on blocked/empty sources; move to fresh YouTube queries and then GitHub if needed.
