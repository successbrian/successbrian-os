---
name: skill-library-maintenance
description: "Use when a SKILL.md exceeds the 100K size limit."
version: 1.0.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Skill Library Maintenance

Keeping curator-managed skills healthy: under the size limit, de-duplicated, and with session detail parked in `references/` rather than inflating SKILL.md.

## When to Use

- `skill_manage(action='patch'|'edit')` returns `{"success": false, "error": "SKILL.md content is N characters (limit: 100,000). Consider splitting..."`
- A skill's SKILL.md has grown bloated from per-session appends (yield tables, tag-rotation maps, session logs).
- You need to consolidate redundant/duplicate rows in a skill.

## Deleting Skills Is Destructive — Check References First

`skill_manage(action='delete')` removes the skill directory and is NOT reversible
through the skill system. Downstream consumers that reference a skill by NAME
fail **silently** when it is gone — the most damaging is cron:

- **Cron jobs** store skill names in `cron/jobs.json` under `"skill"` / `"skills"`.
  A job whose skill is missing is skipped at fire time with `"skill not found,
  skipping"` in the gateway log — the job no-ops, cron still looks alive, and NO
  alert fires. (Sep 2026: 119/319 altair cron jobs referenced `hermes-agent`,
  which was deleted in a shedding sweep; they silently skipped for ~2 days.)
- Other profiles and workflows can also reference a skill by name.

### Pre-deletion check (run BEFORE any bulk delete)
```bash
# count cron jobs in ONE profile that reference a candidate-for-deletion skill
grep -oE '"skill": "<name>"' ~/.hermes/profiles/<profile>/cron/jobs.json | wc -l
# find which profiles reference it at all
grep -rl '"<name>"' ~/.hermes/profiles/*/cron/jobs.json
```
A non-zero count means: keep the skill, OR re-point/clear the `"skill"` field on
every referencing job first, THEN delete.

### Recovery (skill already deleted → cron silently skipping)
1. Locate a canonical copy: `~/.hermes/skills/<category>/<name>` (bundled install)
   or another profile's `~/.hermes/profiles/<other>/skills/<category>/<name>`.
2. Restore: `cp -r <src> ~/.hermes/profiles/<profile>/skills/<category>/<name>`.
3. Reload the registry: `sudo systemctl restart hermes-gateway-<profile>.service`.
4. Verify the skip error is gone:
   `journalctl -u hermes-gateway-<profile>.service --since "60 seconds ago" | grep -c "skill not found"` → 0.

See `references/skill-shedding-2026-09-13.md` for the incident that motivated
this rule (107 skills shed; `hermes-agent` among them broke cron).

## The 100K Limit

- Hermes enforces `MAX_SKILL_CONTENT_CHARS` = 100,000 chars on the SKILL.md body (≈36k tokens). The `description` field is separately capped at 1024 chars.
- `skill_manage` patch AND edit both refuse to write when the *resulting* content would exceed the limit.
- **The 100K limit also applies to SUPPORT FILES, not just SKILL.md.** `skill_manage(action='patch', file_path='references/<x>.md')` enforces the same cap on the target reference file — an over-limit reference returns `references/<x>.md content is 101,636 characters (limit: 100,000). Consider splitting...` and refuses. Oversized reference files (e.g. a playbook that grew past 100K from per-cycle appends) hit this exactly like a bloated SKILL.md; the filesystem `patch` bypass below works on the reference file's path too. When an umbrella's reference file is full, move OLD sections out to a fresh `references/<topic>-archive.md` (support files have no 100K limit when *written* via `skill_manage write_file`) and keep the live file under 100K.
- There is NO warning before you hit it — a skill that has been accumulating yield-table rows per session will silently cross 100K, then every future `skill_manage` edit fails.

## Symptom (exact)

```
{"success": false, "error": "SKILL.md content is 104,248 characters (limit: 100,000). Consider splitting into a smaller SKILL.md with supporting files in references/ or templates/."}
```

The reported number is the WOULD-BE size if the patch applied, evaluated against the CURRENT (unchanged) file. Because a failed patch leaves the file untouched, multiple small `skill_manage` removals each fail independently — you cannot trim incrementally this way. You must either remove enough in one shot to dip under 100K, or use the filesystem tool below.

## Workaround — filesystem `patch` bypasses the check

The plain `patch` tool (`mode='replace'`) edits the SKILL.md file directly with **no size-limit check**, and applies incrementally. Use it to trim an over-limit skill:

1. Find the skill path: `skill_view(name=...)` → read `_source_path`, or `search_files(pattern='<name>', target='files', path='~/.hermes/profiles/altair/skills')`.
2. `patch(mode='replace', path='<skill_dir>/SKILL.md', old_string=..., new_string=...)`.
3. Verify after each edit with `wc -c <skill_dir>/SKILL.md`.

Once under 100K, `skill_manage(action='patch')` works again for normal edits. (The filesystem tool is fine to keep using throughout; it is not subject to the cross-profile guard for your own profile's skills.)

## Consolidation Techniques (proven)

1. **Collapse duplicate DEAD rows in big tables** into a single summary row. Example: 17 rows of `| \`ember\` | DEAD | — | 0 articles returned. |` → one row `| \`ember\` \`gatsby\` ... | DEAD | — | All 0 articles returned. |`. This recovered ~2.7KB across two blocks with zero information loss.
2. **Delete exact-duplicate rows** (same tag/repo scanned at different dates, where one entry is strictly richer than the other — keep the richer one).
3. **Move per-session detail to `references/<session>.md`** via `skill_manage(action='write_file', file_path='references/...')` (support files have no 100K limit), leaving only a one-line pointer in SKILL.md's session-references list.

## Sustainable Pattern (prevent the problem)

- Append session-specific detail (yield tables, transcripts, per-tag notes) to `references/*.md`, NOT to SKILL.md.
- SKILL.md keeps only: triggers, core workflow, durable pitfalls, verification steps, and one-line pointers to reference files.
- If a skill's SKILL.md is pushing past ~50K, that is a signal to move detail out now, before it hits 100K and becomes un-editable via `skill_manage`.

## Pitfalls

- **Failed `skill_manage` patches are not cumulative.** Four small removals each failed because each was still over 100K. Diagnose by reading the error's reported size; if it's still >100K, switch to the filesystem `patch` tool.
- **Support files (`references/`, `scripts/`, `templates/`) are the overflow valve** — use them for bulk/session content so SKILL.md stays lean. `skill_manage(action='write_file')` enforces these subdirs only.
- **Description field** is also size-capped (1024 hard cap; ~60-char routing budget for the index) — keep it a single "Use when ..." sentence with the trigger first.
- **Back up SKILL.md before a large section-move.** When moving a WHOLE section out to `references/` (e.g. an accumulated per-bank/per-cycle reference index, like the `business-credit-scout` case where ~72 one-line bank entries were moved to `references/bank-index.md`), a single `patch` old_string over ~8KB is fragile (fuzzy-match over a huge block). Prefer a tiny Python script that locates section boundaries (e.g. `txt.index("## References")` … `txt.index("## Philosophy")` … `txt.rindex("---", ...)`), extracts the block, writes it to the reference file, and rewrites SKILL.md with a short pointer — and `shutil.copy(SKILL, SKILL + ".bak")` FIRST so a bad rewrite is recoverable. Verify with `wc -c` AND a `grep -n '^## '` section-marker check afterward (frontmatter + section headers all intact).

## Verification

- [ ] `wc -c <skill_dir>/SKILL.md` < 100,000
- [ ] `skill_view(name=...)` still returns valid frontmatter + body
- [ ] Any new session detail landed in `references/`, with a one-line pointer in SKILL.md
