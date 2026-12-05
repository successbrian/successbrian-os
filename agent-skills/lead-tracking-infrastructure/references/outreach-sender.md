# Daily Outreach Sender (outreach_sender.py) — Aug 2026

Brian directly asked Altair to build the daily "reach out" email sender (900 leads/day).
**This supersedes the old "sending is Oliabo Lead's domain" rule** — tracking AND the send
pipeline are now both Altair-owned. (The SKILL.md pitfall #2 saying "sending belongs to
Oliabo Lead, stay in your lane" is now OUTDATED.)

## The tool

`/home/successbrian/scripts/outreach_sender.py` — local, self-contained (stdlib + psycopg2):
- `init` — creates `outreach.campaigns/queue/events/suppression` in ecosystem_central
- `select --limit N` — pulls contactable leads from `people_unified.people.people` (email present)
- `send --limit N --dry-run` — walks the queue WITHOUT sending (safe default)
- `send --limit N` — actually sends (requires campaign status='active')
- SMTP defaults to the Gmail himalaya account (`successbrian.vault@gmail.com`,
  password in `~/.config/himalaya/vault_pass.txt`, port 465 SMTP_SSL)

## Safety + deliverability (hard-won)

1. **Never send without an ACTIVE campaign + explicit user go.** `draft` status is the
   safety gate; `send` blocks until you flip it to `active`.
2. **Warmup ramp required.** Start ~50/day, +50/day to the 900 target. A cold Gmail
   blasting 900/day gets flagged/suspended within days. Sustained 900/day needs a real
   ESP (Amazon SES ~$0.10/1k) on a dedicated sending domain — NOT gmail.com.
3. **Suppression list + unsubscribe link** (CAN-SPAM): unsubscribes/bounces go to
   `outreach.suppression`, and `select` filters them out.

## Gotchas

1. **CREATE SCHEMA needs CREATE ON DATABASE, not just schema access.** `CREATE SCHEMA IF NOT EXISTS`
   still throws `permission denied for database X` unless the role has
   `GRANT CREATE ON DATABASE db TO user`. Grant that + `GRANT ALL ON SCHEMA s TO user`
   before schema-init code runs as a non-superuser.
2. **A lead COUNT is not an AUDIENCE — verify the score spreads.** This session
   `people.pipelines` reported 4.6M "trafficstreemz" rows ALL with `lead_score >= 0.7`
   (100%). A score that stamps everyone hot discriminated nothing — it's a bug, not a
   nurture list. Before emailing "N leads", check the score distribution (count by bucket)
   and name the reachable audience (email present, not suppressed, not already contacted).
3. **Answer "who exactly" before "nurture".** Brian will call out a generic verb with no
   concrete audience ("who are you planning to nurture?"). Name the specific reachable
   list and its size before describing a nurture/outreach sequence.
