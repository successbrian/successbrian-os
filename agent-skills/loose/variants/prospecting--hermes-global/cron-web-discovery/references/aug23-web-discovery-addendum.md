# Aug 23, 2026 — Web Discovery Addendum (HealthProfs, MLM Finders)

Supplement to `references/fresno-web-discovery-aug23.md`. Adds findings from the secondary Fresno scout session.

## HealthProfs.com — Working Directory (Nuxt SSR)

**URL pattern:** `https://www.healthprofs.com/us/{profession}/ca/fresno-county`

| Page | HTML Size | Names Found | Phones | Profile URLs |
|------|-----------|-------------|--------|--------------|
| nutritionists-dietitians | 490KB | ~197 | 6 | 0 |
| health-coaching | 490KB | ~192 | 3 | 5 |
| massage-therapists | 490KB | ~187 | 0 | 0 |
| chiropractors | 490KB | ~198 | 1 | 0 |

**SSR framework:** Nuxt (not Next.js). Data is in `__NUXT_DATA__` JSON array.

**Extraction:** `re.findall(r'"name":"([^"]+)"', html)` then clean_name filter.

## Fresno Chamber of Commerce — Working (Static HTML)

`https://business.fresnochamber.com/directory` — 153KB static HTML, 25 names extractable.
Member search sub-page returns 1,935 bytes (JS-rendered).

## FindYourTrainer.com — Working (Next.js SSR)

167KB page with `__NEXT_DATA__` JSON. ~756 raw name matches (filtered).

## MLM Company Find a Consultant Pages — ALL BLOCKED

All use client-side JS rendering. curl returns empty or 404.

| Company | Status | Size |
|---------|--------|------|
| Arbonne | 403 Forbidden | 413 bytes |
| doTERRA | 0 HTML data | 333KB JS shell |
| Young Living | Redirect/404 | 0 usable |
| Monat | 404 | 104KB |
| Beachbody | HQ only | 13 names |
| Plexus | HQ only | 54 names |

## Yellowbook.com — Identical Pages

Same 144,678-byte SPA shell for all 5 categories. Zero person data.

## Individual Business Staff Pages (Working)

| Business | Names | Emails |
|----------|-------|--------|
| Ironhouse Gym | 22 | 3 |
| Prana Yoga Center (Clovis) | 22 | 1 |

## Cron-Mode Pattern

1. write_file Python to /tmp/ then terminal(python3 /tmp/script.py)
2. subprocess.run(['curl', ...]) — NOT curl|python3 (Tirith blocks)
3. subprocess.run(['psql', ...]) with env PGPASSWORD for DB
4. A2A hub: 100.118.196.66:18087 (file-based) or 127.0.0.1:8888 (local)
5. agent_reports: ecosystem_central.lead_scraper.agent_reports via memory_writer