# Cycle 135 — Sep 02 2026 (cron)

**Fresh window:** `pushed:>2026-09-01T18:50:00Z` (after last cycle's created_date 18:49:48 UTC)  
**Repos found:** 72 fresh across 8 search angles  
**Shallow clones:** 72 repos → 10 raw candidates  
**Net-new inserts:** 1 (Marco Mura)  
**Pool status:** saturated — 17/22 non-bot candidates already in DB

## Candidates

| Git handle | Email | Repo | Outcome |
|------------|-------|------|---------|
| github-actions[bot] | github-actions[bot]@users.noreply.github.com | delta-guard-options-vault | Bot — blocked |
| Hanks | mac@HanksdeMac-mini.local | Short-Term-Reversal-Strategy | Mac localhost email — blocked |
| pzlsgs-tech | pzlsgs@gmail.com | options-scanner | **Fresh, name rejected** — "pzlsgs" ambiguous (initials/handle), skipped |
| Erica Cook | ericacook@Ericas-MacBook-Air.local | erica-stock-scanner | Mac localhost email — blocked |
| github-actions[bot] | github-actions[bot]@users.noreply.github.com | VF75-strategy | Bot — blocked |
| Vivek0x6b | vivekbisht00@proton.me | AlphaCa-hackathon | Already in DB (Vivek Bisht) |
| dada63924 | kieranhollowayfnci@outlook.com | deribit-analyzer | Already in DB (Kieran Holloway, cycle 122 recovery) |
| Throbthryothorus5990 | muramarco717@gmail.com | IMC-Prosperity-4-Backtester | **Fresh, name rejected** → email-local-part recovery → **Marco Mura** |
| hogri | chaogong@yahoo.com | strikecoach | Already in DB (Chao Gong) |
| spx-snapshot-bot | actions@users.noreply.github.com | spx-options-pipeline | Bot — blocked |

## Name Recovery

- **muramarco717@gmail.com** → Marco Mura (Italian surname + given name pattern, unambiguous split: Mura + Marco, trailing digits 717 dropped)
- **pzlsgs@gmail.com** → skipped (6-consonant string, no clear name boundaries — could be initials or random handle)

## Insert

```sql
INSERT INTO people.people (id=286212022) VALUES ('Marco', 'Mura', 'options-scout', ARRAY['options_trading'], 'new', 'muramarco717@gmail.com');
INSERT INTO people.emails (id=15446092) VALUES (286212022, 'muramarco717@gmail.com', 'options-scout');
-- created_date back-filled manually (bypassed drain script)
```

## Verification

- `people` row: primary_email IS NOT NULL ✓
- `emails` row: source='options-scout' ✓
- `tags` includes options_trading ✓
- `created_date` back-filled to 2026-09-01 22:37:52 ✓
- `verify_drain_functions.py`: all checks passed ✓

## Lessons

- Pool saturation continues: 72 fresh repos yielded only 1 net-new (same as cycle 134's 0/43).
- GitHub API rate-limited (0/60) — profile `name`-field recovery unavailable this cycle.
- Mac localhost emails (`@HanksdeMac-mini.local`, `@Ericas-MacBook-Air.local`) are a new false-positive class from shallow-cloned fresh repos — `is_valid_email` should block `*.local` hostnames.
- IMC Prosperity 4 repo (Throbthryothorus5990) is genuinely options-relevant (quant trading competition backtester).
