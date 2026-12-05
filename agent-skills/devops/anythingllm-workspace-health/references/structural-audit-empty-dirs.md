# Structural Audit — Empty Category Dirs + SQL Insert Gotchas (Aug 21 2026)

Two learnings from the Aug 21 6am conflict-detection audit that extend the
SKILL.md body.

## 1. Missing-structure is a distinct audit signal from stale-content

The conflict-detection phase greps for stale *content* (R720, DDR3, gamma-pipeline,
"mechanical dream", "A2A only", "no PostgreSQL"). But a "0 hits" result is only a clean
bill of health if the KB actually has structured content to go stale.

Under `collector/hotdir/workspace-files/`, these 10 category dirs are EMPTY 0-file shells:

`agent-ecosystem`, `agents`, `hardware-fleet`, `docs`, `sops`, `knowledge`,
`people-pipeline`, `analysis`, `dealsdesk`, `generated`.

Knowledge lives ONLY in flat `daily-distill-*.md` + `ecosystem-knowledge-*.md` snapshots
at the top level. The structured tree was never populated.

**Consequence:** an audit that reports "0 stale-arch hits" is often clean *because there
is no structured knowledge to go stale*, not because the KB is healthy. Do NOT report a
clean bill of health from a zero-hit grep alone.

**Action when dirs are empty:**

```bash
cd /home/successbrian/anything-llm/collector/hotdir/workspace-files/
for d in agent-ecosystem agents hardware-fleet docs sops knowledge people-pipeline analysis dealsdesk generated; do
  n=$(find "$d" -type f 2>/dev/null | wc -l); echo "$d: $n files";
done
```

If all (or most) return 0, flag "populate-or-prune the empty category dirs" as an SBOS
action item instead of declaring the workspace clean.

## 2. Writing dreams / question_engine rows from cron — SQL insertion gotchas

### `key_findings` is `text[]`, not `text`

`altair.agent_dreams.key_findings` is a PostgreSQL array (`_text`). A plain quoted string
throws:

```
ERROR: malformed array literal: "..."
DETAIL: Array value must start with "{" or dimension information.
```

Wrap it in `ARRAY[...]` with one element per finding:

```sql
INSERT INTO altair.agent_dreams (agent_name, category, summary, key_findings, mood, next_dream_focus)
VALUES ('altair', 'anythingllm-conflict-audit', 'summary text',
  ARRAY['finding one', 'finding two'], 'calm', 'next focus');
```

`summary` and `full_log` are plain `text` — quoted strings are fine there.

### Heredoc beats `psql -c` for multiline SQL (and beats temp-file too)

`psql -c` breaks on multiline strings with single quotes/newlines. The SKILL.md recommends
`write_file` + `psql -f`, but a shell heredoc in `terminal()` is simpler — one call, no
temp file, and the single-quoted delimiter disables shell interpolation:

```bash
psql -h /var/run/postgresql -U successbrian -d llm_trainer <<'SQL'
INSERT INTO altair.agent_dreams (agent_name, category, summary, key_findings)
VALUES ('altair', 'cat', 'summary', ARRAY['a', 'b']);
SQL
```

Verified working Aug 21. Prefer heredoc over temp-file for one-off inserts; use temp-file
only when the SQL must be re-run or reviewed later.

## 3. `question_engine` vs `action_items` live in DIFFERENT databases

- `altair.question_engine` → database **`llm_trainer`** (schema `altair`).
- SBOS `action_items` → database **`ecosystem_central`**, schema **`altair`** (NOT
  `public.action_items` in `llm_trainer` — that table does not exist there).

See `postgres-database-verification` for the full `action_items` schema.
