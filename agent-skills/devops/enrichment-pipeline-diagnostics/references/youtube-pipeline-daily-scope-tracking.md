# YouTube Pipeline Daily Scope Tracking (Sep 13, 2026)

A cumulative daily snapshot at 00:05 UTC on Node Zero gives a clean picture of the
YouTube influencer-enrichment pipeline size and enrichment progress over time.

## What to Record

1. **Cumulative size** (always-growing baselines):
   - `total_channels` — from `people.yt_channels`
   - `total_videos` — from `people.yt_videos`
   - `channels_with_emails` — `emails IS NOT NULL AND array_length(emails,1) > 0`
   - `channels_with_social_links` — `social_links IS NOT NULL AND social_links != '{}'`

2. **Daily delta (last 24h)**:
   - `new_channels_24h` — `created_at >= NOW() - INTERVAL '24 hours'`
   - `new_videos_24h` — same window on `yt_videos`
   - `new_emails_24h` — channels enriched with emails in last 24h

3. **Coverage rates**:
   - Email coverage % = `channels_with_emails / total_channels * 100`
   - Social coverage % = `channels_with_social_links / total_channels * 100`

4. **Influencer tiers** (use `subs` column, cast to bigint):
   - tier 1M+ | tier 100K–1M | tier 10K–100K | tier under 10K

5. **Social platform breakdown**:
   - Count channels where `social_links ? 'instagram'` / `'twitter'` / `'tiktok'` / `'linkedin'`

6. **Outreach-potential metrics**:
   - `unique_email_domains` — via `LATERAL unnest(emails)` + `split_part`
   - `unmatched_email_channels` — channels with emails NOT linked to `people.people`

7. **Identity-resolution gaps** (for optimization targeting):
   - Channels with emails but not in `people.people` → identity-resolution targets

## Deployment Pattern

- Runs **on Node Zero** (srv1485029, 100.118.196.66) at `OnCalendar=00:05 UTC` via systemd timer.
- Service runs as `User=root`; DB auth via `.pgpass` (no plaintext password in the unit).
- Script written to `/root/.hermes/scripts/yt-pipeline-daily-snapshot.py`.
- Uses `memory_writer` PG role for local `people_unified` reads and Alpha `ecosystem_central` writes.
- `.pgpass` must contain the `memory_writer` / `Writer2026X` entries for both `localhost` and `100.118.53.47`.

## Pitfalls

- **`.pgpass` missing for `memory_writer`**: `psql -h 100.118.53.47` fails silently without a `.pgpass` entry. The PG role exists but the file does not — add the entry, do not set `PGPASSWORD=Writer2026X` in the service unit (security review flags plaintext passwords).
- **`subscriber_count` vs `subs`**: the `people.yt_channels` table uses `subs` (text type), not `subscriber_count`. Cast with `subs::bigint`.
- **`localhost` is node-relative**: this snapshot must run on Node Zero, not Alpha. When deployed on Alpha, `localhost` resolves to Alpha's own DB, not Node Zero's pipeline.
- **`social_links ? 'instagram'`** requires `social_links` to be non-null and not `'{}'`. Filter first: `WHERE social_links IS NOT NULL AND social_links != '{}'`.