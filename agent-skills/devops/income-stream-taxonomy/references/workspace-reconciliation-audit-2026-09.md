# Workspace Reconciliation Audit (Sep 2026)

Concrete findings from reconciling `money_flow.anythingllm_workspace_ids` against the real
AnythingLLM SQLite DB (`/home/successbrian/anything-llm/storage/anythingllm.db`).

## The two sources of truth DISAGREE

1. **AnythingLLM SQLite** (`workspaces` table) — 21 real workspaces. Source of truth for what exists.
2. **`ecosystem_central.anythingllm_workspaces`** (PG registry table) — had only 1 row (stale/out of sync). Do NOT trust it; rebuild from SQLite.
3. **`money_flow` reference rows** — reference slugs, some of which are ghost.

## Naming convention (Brian's rule)

Workspace slugs are INTERNAL-purpose slugs, NOT customer-facing product names. Real slugs use
suffixes like `-mlm-skin`, `-mlm-business`. Bare slugs in money_flow are usually ghost.

## Ghost slugs (referenced in money_flow, DON'T exist in SQLite)

| Referenced (ghost) | Actual workspace |
|---|---|
| `cryptostreemz` | `cryptostreemz-mlm-skin` |
| `gotbackup` | `gotbackup-mlm-business` |
| `trafficstreemz` | `trafficstreemz-mlm-skin` |
| `affiliate-promotion` | (missing — create) |
| `muncheye` | (missing — create) |

## Orphan workspaces (exist in SQLite, no money_flow stream wired)

`aegeanvedaflow-mlm-skin`, `ai-agency`, `ai-appliances-coaching`, `ecosystem-archive`,
`gotta-have-traffic-mlm-business`, `rural-freeze-prep`, `sbos-tools-services`,
`zilara-mlm-business`.

Note: `ecosystem-archive` and `sbos-tools-services` are intentionally infra/archive — not streams.

## Missing MLM products (have workspace, NO money_flow stream at all)

- **Zilara** (alkaline water) — workspace `zilara-mlm-business`, no system/stream.
- **Gotta Have Traffic (GHT)** — workspace `gotta-have-traffic-mlm-business`, no stream.
- **AegeanVedaFlow** — workspace `aegeanvedaflow-mlm-skin`, no stream.
All three need a system + stream group + streams added (with the CHECK-constraint update).

## Reconciliation SQL

```sql
-- distinct slugs referenced in money_flow (compare against SQLite)
SELECT DISTINCT unnest(anythingllm_workspace_ids) AS slug
FROM money_flow WHERE transaction_type='adjustment' AND anythingllm_workspace_ids IS NOT NULL
ORDER BY 1;
```

```bash
# actual slugs from SQLite (source of truth)
sqlite3 /home/successbrian/anything-llm/storage/anythingllm.db "SELECT slug FROM workspaces ORDER BY slug;"
# doc counts per workspace (column is workspaceId, NOT workspace_id)
sqlite3 ... "SELECT w.slug, COUNT(wd.id) FROM workspaces w LEFT JOIN workspace_documents wd ON wd.workspaceId=w.id GROUP BY w.id;"
```

## Other findings
- `agentic_systems` table (ecosystem_central) is EMPTY — designed registry never populated.
- `sbos-tools-services` workspace has 241 docs = a dumping ground that needs splitting into proper topic workspaces.
