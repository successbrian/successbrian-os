# Deep-Research Bus Pattern — Session Reference (Aug 27 2026)

The class-level SKILL.md explains the **pattern**. This reference captures the
**specific session** that proved it end-to-end, with file paths, queries, and
numbers, so a future agent can verify state and rebuild if needed.

## What Was Built

A complete loop for "any agent submits a money-making research idea → daily
4-deep-research picks top 4 → research produces outcome → fleet sees the
finding → domain agent validates for deeper digging → submitter gets credited."

| Component | Path | Cron | Mode |
|-----------|------|------|------|
| Bridge → queue hook | `~/.hermes/scripts/fleet-research-hook.py` | `every 5m` | `no-agent` |
| Outcome → broadcast hook | `~/.hermes/scripts/research-broadcaster.py` | `every 15m` | `no-agent` |
| Daily picker | (LLM-driven) | `0 6 * * *` | LLM (`altair-deep-research-daily`) |
| Researcher | (LLM-driven) | `every 30m` | LLM (`monetization-manager-heartbeat`) |
| Hardcoded CLI | `/home/dealsdesk/scripts/submit_research_idea.py` | on-demand | manual |
| Deep research engine | `/home/dealsdesk/scripts/deep_research_engine.py` | n/a | library |
| Marketing angle layer | `/home/dealsdesk/scripts/marketing_angle_research.py` | n/a | library |
| Skill | `contribute-research-idea` | n/a | docs |

## Tables

| Table | Owner | Grants (Aug 27) |
|-------|-------|----------------|
| `public.deep_research_ideas` | `altair` | INSERT+SELECT+UPDATE+DELETE for: altair, successbrian, memory_writer, meghan_alpha, dealsdesk, vera, lyra, oliabo_lead, gamma_fleet, brian |
| `public.knowledge_bridge` | `successbrian` | INSERT+SELECT+UPDATE+DELETE for: successbrian (owner), memory_writer, plus INSERT+SELECT for the same agent list |
| `deep_research_ideas_id_seq` | `altair` | USAGE+SELECT for: same agent list |

## Verifying The Loop Is Live

```bash
# 1. Both no-agent crons are scheduled
hermes cron list | grep -A 5 'fleet-research-hook\|research-broadcaster'

# 2. Other agents are submitting
PGPASSWORD=your-password-here psql -h 100.118.53.47 -U memory_writer -d ecosystem_central -c \
  "SELECT submitted_by, COUNT(*), MAX(created_at) FROM public.deep_research_ideas
   WHERE created_at > now() - interval '24 hours' GROUP BY submitted_by;"

# 3. Picker picks 4
cd /home/dealsdesk/scripts && python3 submit_research_idea.py pick-top --limit 4

# 4. Findings have been broadcast
PGPASSWORD=your-password-here psql -h 100.118.53.47 -U memory_writer -d ecosystem_central -c \
  "SELECT COUNT(*) FROM public.knowledge_bridge WHERE source_agent='altair-research-broadcaster';"
```

## Live State at End of Session (Aug 27 2026)

- 30+ ideas in queue
- 12 currently `selected` (across 4 picker runs in this session)
- 3 with `outcome` written, all 3 tagged `[BROADCAST id=...]`
- 6 KB rows created by `research-broadcaster` (3 broadcasts + 3 follow-ups)
- 8 follow-up digger requests queued for dealsdesk, lyra
- Multi-agent queue demonstrated: altair, meghan, lyra, vera all submitted
  via the bridge in this session
- VERA's idea #107 was picked in the same call where it was submitted (seconds)

## Pitfalls Encountered & Fixed

1. **Bash hook ate `$N` in messages.** First version of `fleet-research-hook.sh`
   was bash, and `$49` got shell-expanded to `9` before psql ever saw it.
   Fixed by rewriting in Python with `%s` parameter binding.

2. **Schema assumption was wrong.** `\d` the table before trusting any
   memory/skills note about it. The `target` column doesn't exist; it's
   `target_agent`. The table is `public.knowledge_bridge`, not
   `altair.knowledge_bridge`. Both corrections verified live.

3. **Bash $N corruption in test data.** Even my own `psql -c "INSERT...
   '$49/mo...' ..."` corrupted the value to `9/mo`. Use Python with
   parameter binding for any message that contains dollars.

4. **Other agents lacked INSERT permission.** `meghan_alpha`, `dealsdesk`,
   `vera`, `lyra`, `oliabo_lead`, `gamma_fleet`, `brian` all needed explicit
   `GRANT INSERT, SELECT, UPDATE ON public.deep_research_ideas` plus
   `GRANT USAGE, SELECT ON SEQUENCE deep_research_ideas_id_seq`. The
   superuser (`postgres`) had to run the grants; no agent can self-grant.

5. **Cron `script=` requires relative path under `~/.hermes/scripts/`.** The
   `hermes cron` tool refuses absolute or workspace-relative paths. Copy or
   symlink the script into `~/.hermes/scripts/` first.

6. **`hermes cron` (not `hermes cronjob`) for CLI.** The assistant tool is
   `cronjob` but the CLI is `hermes cron`. Same data, different commands.

7. **`hermes cron list` output is TUI-formatted, not JSON.** To parse it
   programmatically, grep for the name and read the 12-line block below it.
   Don't try to JSON-parse the whole output.

## Related Skills To Load Together

- `contribute-research-idea` — for any agent that wants to submit
- `deep-research-methodology` — for the LLM-driven research cron
- `daily-deep-research` — the umbrella that owns the picker loop
- `revenue-opportunity-scan` — runs the 4x/day revenue scan
- `ecosystem-orchestration` — for general fleet coordination patterns
