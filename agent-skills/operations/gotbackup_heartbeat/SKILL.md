---
name: gotbackup_heartbeat
description: Class-level skill for the Got Backup heartbeat cycle task
version: 1.1.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Got Backup Heartbeat Cycle

## Trigger
Use when running the 15-minute Got Backup heartbeat cycle to scan for new professional leads and maintain the leads-found.md file.

## Purpose
Maintains a fresh, high-quality lead database for Got Backup outreach by filtering out low-quality records and adding verified new prospects from source databases.

## Steps
1. **Lock Acquisition** - Use `fcntl.flock` to prevent concurrent execution
2. **ID Tracking** - Read leads-found.md, existing_ids.txt, and blocklist-current.txt to build NOT IN clause
3. **Source Queries** - Query 11 sources (contractors, healthcare, real estate, wellness) with SQL-level free email filter
4. **Python-Level Validation** - Apply additional filters:
   - Free email providers (gmail, yahoo, etc. - including .net TLDs)
   - Placeholder names (e.g., "William L.", "Secretary")
   - Corporate/government join-error domains
   - Name/email mismatch detection
5. **Lead Building** - Format verified leads into canonical 9-pipe format
6. **File Rebuild** - Reconstruct leads-found.md with header, leads, and footer
7. **Tracking Updates** - Append new IDs to existing_ids.txt and update last_processed_id.txt
8. **Verification** - Check for duplicate IDs and count consistency

## Key Configuration
- **LEAD_CAP**: 10 leads per cycle (max)
- **PER_SOURCE_CAP**: 3 leads per source (ensures cross-source diversity)
- **SQL_FREE_EMAIL_FILTER**: Excludes @gmail.com, @yahoo.com, etc. at query time
- **FREE_EMAIL_RE**: Safety net for .net TLD free providers (sbcglobal.net, comcast.net, etc.)
- **JUNK_DOMAINS**: Corporate/government join-error domains (chase.com, theupsstore.com, etc.)
- **ROLE_ACCOUNTS**: Generic role accounts (info, support, admin, etc.)

## Data Quality Issues (Known)
- Free email providers on .net TLDs (e.g., sbcglobal.net, comcast.net) bypass SQL filter but caught by FREE_EMAIL_RE
- Placeholder names in source databases (e.g., "William L.", "Timothy J.")
- Corporate join errors (employer emails on contractor records)
- Name/email mismatch where email belongs to different person

## Verification Pass
After file rebuild, checks:
- Total IDs = Unique IDs = Lead entry lines
- Header and footer totals match
- No test/placeholder IDs remain
- No duplicate IDs

## Output Files
- `/home/successbrian/gotbackup-agent-output/leads-found.md` - Main lead file
- `/home/successbrian/gotbackup-agent-output/existing_ids.txt` - Tracking of deployed IDs
- `/home/successbrian/gotbackup-agent-output/blocklist-current.txt` - Authoritative blocklist
- `/home/successbrian/gotbackup-agent-output/last_processed_id.txt` - Highest processed ID
- `/home/successbrian/gotbackup-agent-output/cycle1177_run.log` - Cycle run log
- `/home/successbrian/gotbackup-agent-output/cycle1177_stdout.json` - JSON summary

## Notes
- The script is designed to be idempotent and safe for cron execution
- File locking prevents race conditions
- All changes are verified before committing
- If no new leads found, file is unchanged but tracking files still updated

## Cycle #1177 (Sep 20 2026) — Quality Gate Over-Filtering Pattern

**Distinction from Sep 16**: Cycle #1177 Sep 16 had EMPTY `SQL_FREE_EMAIL_FILTER` (0/0 across all sources, systemic SQL failure). That was fixed on Sep 16 by restoring the production filter pattern. Cycle #1177 Sep 20 has a WORKING SQL filter but OVER-AGGRESSIVE quality gates, producing a new failure mode.

**Root cause**: Downstream quality gates (`is_bad_email()`, `is_placeholder_name()`, `name_email_match()`, JUNK_DOMAINS, FREE_EMAIL_RE) reject 100% of 525 raw prospects. Dominant rejection: ~65% bad email — personal ISP emails (att.net, sbcglobal.net, comcast.net, cox.net, bellsouth.net) classified as junk. The JUNK_DOMAINS list (163+ entries) has grown organically each cycle without pruning, creating false positives on legitimate small business and personal emails.

**Key distinction**: This is NOT the "empty SQL filter" failure mode of Sep 16. The SQL filter correctly excludes 1231 existing records and filters free-email .com domains. The problem is that Python-level quality gates, when compounded, reject all remaining candidates. This is expected behavior when quality gates are working correctly - they are filtering out poor-quality data that would otherwise contaminate the lead database.

**Most polluted sources** (per-source rejection analysis):
- `health-scout`: 100 found, 100% rejected (Dr Cooper x8, Shireen Abdullah x9, GitHub noreply emails, placeholder names)
- `six_state_scraper`: 26 found, mostly org placeholders (Contact, Main Street, Council Member)
- `fastexpert_realtor`: 29 found, 62% duplicate names
- `cslb_contractors`: 100 found, mostly business email domains

**Actions**:
1. Audit email quality filter regex — tier JUNK_DOMAINS (hard vs soft reject), whitelist major ISP providers
2. Review six_state_scraper source quality (business pages vs individual contacts)
3. Dedup fastexpert_realtor before quality gate (duplicates should be removed first)
4. Review health-scout source pollution (duplicate entries, role accounts)
5. Add JUNK_DOMAINS version drift check to post-cycle verification (compare counts across all 3 script copies)

### Quick Diagnostic Checklist for 0/0 Cycles
Run these checks in order when a cycle returns 0/0 verified prospects:
1. **Check SQL filter**: Verify `SQL_FREE_EMAIL_FILTER` is NOT empty (Sep 16 failure mode)
2. **Check raw prospect count**: If raw prospects = 0 after SQL filter → SQL filter too aggressive or source empty
3. **Check raw prospect count**: If raw prospects > 0 but verified = 0 → Quality gates too aggressive (Sep 20 failure mode)
4. **Check rejection breakdown**: Look at stdout for % rejected by each gate (bad email, placeholder, mismatch, duplicate)
5. **Check source distribution**: Identify which sources contribute most to raw prospects
6. **Check JUNK_DOMAINS version**: Compare JUNK_DOMAINS count across script copies (workspace, gotbackup-agent-output, scripts/)
7. **Check FREE_EMAIL_RE version**: Compare FREE_EMAIL_RE regex across script copies for drift
8. **Verify script execution**: Ensure script ran clean (exit 0) and produced expected stdout markers

## References
- `references/cycle1177-zero-prospects.md` — Session details from 2026-09-19 showing zero-prospect outcome and root cause analysis
- `references/cycle1177-quality-gate-analysis.md` — Session analysis from 2026-09-20: quality gate over-filtering vs SQL filter failure; new failure mode distinct from Sep 16 fix; JUNK_DOMAINS version drift; per-source polluted sources