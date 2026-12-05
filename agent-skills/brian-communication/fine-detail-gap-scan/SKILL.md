---
name: fine-detail-gap-scan
description: Find one fine detail Brian stated that Altair might misread.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Fine-Detail Gap Scan

Use when Brian asks to find where Altair might be misunderstanding his statements, or when running the daily understanding-gap detection cycle (daily, at cron). Scans Brian's recent statements against stored knowledge to find ONE fine detail that is ambiguous, conflicting, or easy to get wrong.

## Process

1. **READ recent statements** — Query `altair.user_daily_log` for the last 14 days:
   ```sql
   SELECT log_date::text, category, content 
   FROM altair.user_daily_log 
   WHERE log_date >= current_date - 13 
   ORDER BY log_date, id;
   ```

2. **READ known facts** — Query `altair.second_brain` (unexpired, recent):
   ```sql
   SELECT content FROM altair.second_brain 
   WHERE expires_at > now() 
   ORDER BY created_at DESC LIMIT 50;
   ```

3. **COMPARE for fine-detail points** — Look for:
   - Specific numbers, exact names, precise scopes, subtle preferences
   - Conflicts between entries (different values for the same fact)
   - Ambiguous language ("up to a ceiling", "for now", "MORE frequent")
   - Decisions made but not formally recorded (empty answer fields in brian_decisions)
   - Hardcoded values that drift (balances, URLs, ports, model versions)
   - Overdue recheck_registry entries with EMPTY/null content (cannot be individually verified, need Brian's decision on bulk action vs. archival) — these are NOT surfaced by daily_log or second_brain comparison but are high-value gaps. Query: `SELECT COUNT(*) FROM altair.recheck_registry WHERE last_verified_at IS NULL OR content IS NULL OR content = '';`
   - MASS-EMPTY recheck_registry: if ALL entries (or >90%) in the recheck_registry have empty/null content, the system is blocked end-to-end — you cannot verify individual items that have nothing to verify. Surface this as a single Brian decision: archive the entire registry, rebuild it, or selectively restore key entries. Do NOT waste cycles trying to verify empty content one by one.

5. **CHECK for duplicates — use the dedup script FIRST when 50+ entries exist**:
   ```sql
   psql -h localhost -U altair -d ecosystem_central -f references/question-engine-dedup.sql
   ```
   This groups all unanswered questions by topic, shows counts and sample IDs. Treat ALL topics with 3+ variants as already-asked — do NOT insert a second question on those topics. Then skip to the end of the result set for substantive questions on underrepresented topics.
   
   **Manual fallback** (if script unavailable): query `SELECT id, asker, created_at, question FROM altair.question_engine WHERE answered_at IS NULL AND target='brian' ORDER BY created_at DESC;` then group by topic keywords (Qwen3.6, Crew2 blast, daily_log, Node Zero, worker-memory, Content360, etc.). Never insert on a topic with 3+ variants.

5. **PICK the ONE highest-value clarification** — Prioritize:
   - Conflicts with high blast radius (e.g., conflicting numbers that affect many agents)
   - Decisions made but not recorded (empty brian_decisions.answer)
   - Specific technical parameters that determine correct action
   - NOT broad strategy — find the precise thing that could go wrong

5.5 **VERIFY critical findings are captured** — After identifying gaps, cross-reference against second_brain entries marked **critical** or labeled as **case studies**. These may not look like "fine details" (they're diagnostic rules or troubleshooting procedures) but Brian explicitly labeled them as essential knowledge. Example: a rule like "when cycle returns 0/0 across ALL sources, check SQL_FREE_EMAIL_FILTER FIRST" — labeled CRITICAL in SOUL.md but may have NO corresponding question in the engine. Every critical-finding from second_brain must have a question_engine entry or be explicitly deferred with a reason. This is the highest-impact miss risk — critical findings can slip through because they don't look like "fine details" during Step 3's comparison.

6. **INSERT the single question** — Only if not already asked:
   ```sql
   INSERT INTO altair.question_engine (asker, target, question) 
   VALUES ('altair', 'brian', '<single question>');
   ```

7. **If nothing is worth asking** — Do not insert. Report IDLE. Never force a question.

## Pitfalls

- **Never insert a duplicate** — always check question_engine first. Many questions accumulate; duplicates waste Brian's attention. Dedup is conceptual (same topic + same decision needed), not string-match. E.g., three existing DeepSeek questions on policy/routing/top-up don't cover "what's the CURRENT verified balance" — a fourth question was still warranted.
- **Never ask broad questions** — "What's your overall strategy?" is NOT a fine detail. Find the specific parameter, number, or scope boundary.
- **Never ask multiple questions** — ONE question per cycle. If two conflicts are equally important, pick the one with higher consequence or blast radius.
- **Don't mistake observations for directives** — Altair's own discoveries (e.g., "table X has no constraint") are not Brian's fine details unless Brian stated them. Focus on what Brian said or decided.
- **Empty log days are fine** — If the 14-day log has few entries, second_brain becomes the primary comparison source (it holds older Brian statements still in effect). Don't force a finding from nothing.
- **Populated-but-useless log entries** — When user_daily_log contains entries but they are ALL meta-directives about the logging system itself (e.g., "Brian wants Altair to record important things daily"), they provide zero substantive data for comparison. Content-check, don't count-check. Treat as equivalent to an empty log and fall entirely to second_brain.
- **Question engine noise is signal** — Heavy duplication (e.g., same topic 40×) means that topic is a chronic issue. The few UNIQUE unanswered questions are more valuable than the many repeated ones. Deduplicate aggressively before selecting. Expect 100+ unanswered entries with ~80% being variants of 2-3 topics (email tracking quality, HOLD enforcement, DeepSeek balance, heartbeat reports, second_brain format, phone quality gate, AI inference plan, chapter-scrutiny gate). When paginating results, substantive questions often appear after the noise — skip to the END of the result set first (ORDER BY id DESC LIMIT 5 to see newest/oldest first). **CRITICAL: if a topic already has 3+ near-identical variants in the question engine, NEVER insert a new question on that topic — it is already being surfaced repeatedly and not answered. Move on to the next topic.** Topics like Node Zero (3 variants), graph canonical layer (7 variants), income stream merge (6 variants), and Saturday Crew2 blast (3 variants) should be treated as already-asked.
- **Dedup SQL topics must be updated as new topics emerge** — The `question-engine-dedup.sql` reference script has hardcoded topic groupings. When a new class of question appears (e.g., chapter-scrutiny gate, Einstein/resource corollary, second_brain research format, AI inference plan, phone quality gate, heartbeat reports), add it to the SQL's CASE statement before running the dedup check. Otherwise it falls into 'other' and is indistinguishable from truly ungrouped noise. This is a recurring maintenance task for the skill.
- **`$` in psql `-c` strings gets shell-expanded** — Dollar amounts like `$48.70` or PostgreSQL dollar-quoting `$$` in inline SQL via terminal -c will be interpreted by bash as variables (empty or wrong). Result: garbled values in the DB. Fix: write SQL to a file and use `psql -f <file>`, or escape every `$` as `\`. Always verify inserted values with a SELECT after write.
- **Verify file conflicts against disk, not claims** — When second_brain entries or memory notes conflict about which file, config, or script is correct (e.g., underscore vs hyphenated filename), verify against actual disk state — compare file sizes, modification dates, and content directly. Do not rely solely on database or memory claims; check for `.bak` files as they may contain the prior canonical version.
## Write-back after every cycle — use [references/fine-detail-scan-writeback-template.md](references/fine-detail-scan-writeback-template.md) for structure; tag entries `fine-detail`
- **Question engine dedup script** — When the question engine has 50+ unanswered entries, run `psql -h localhost -U altair -d ecosystem_central -f references/question-engine-dedup.sql` to group by topic and identify which topics already have 3+ variants (stop inserting on those) and find the single highest-value unasked question on an underrepresented topic. This is faster and more reliable than manual pagination.
- **Script/file conflicts** — When second_brain entries conflict about which file/script is correct, use [references/script-verification-technique.md](references/script-verification-technique.md) to resolve against disk state before asking Brian.
- **brian_decisions empty answer = high priority** — When a decision was made but `answer` field is NULL in `brian_decisions`, this is a critical gap. The exact decided parameters are likely missing and scripts/agents will fall back to wrong defaults.

## Key Tables

| Table | Use |
|-------|-----|
| `altair.user_daily_log` | Brian's recent statements (14-day rolling window) |
| `altair.second_brain` | Stored verified facts, lessons, Brian directives |
| `altair.question_engine` | Existing unanswered questions (dedup check) |
| `altair.brian_decisions` | Brian's locked decisions (check for empty answer fields) |
| `altair.recheck_registry` | Items due for re-verification (may surface conflicts) |

## Connection

All queries: `psql -h localhost -U altair -d ecosystem_central`
