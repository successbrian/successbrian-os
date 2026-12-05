# Revenue Stream Mapping Methodology (Aug 23, 2026)

## Context
This session performed a full audit of the `money_flow` table in `ecosystem_central` against the 15 live AnythingLLM workspaces, identifying ghost references and proposing a cleaned taxonomy.

## Process Overview

### 1. Discover Live Workspaces
```bash
# SQLite (live DB, not Postgres)
sqlite3 /home/successbrian/anything-llm/server/storage/anythingllm.db \
  "SELECT id, name, slug FROM workspaces;"
```

### 2. Document Workspace Contents
```bash
sqlite3 /home/successbrian/anything-llm/server/storage/anythingllm.db \
  "SELECT w.slug, COUNT(d.id) as doc_count
   FROM workspaces w
   LEFT JOIN workspace_documents d ON d.workspaceId = w.id
   GROUP BY w.id, w.slug
   ORDER BY w.slug;"
```

### 3. Audit money_flow References
```sql
-- Check reference rows (transaction_type = 'adjustment')
SELECT category, anythingllm_workspace_ids, owning_agent
FROM money_flow
WHERE transaction_type = 'adjustment';

-- Check all transaction rows
SELECT id, category, anythingllm_workspace_ids, owning_agent
FROM money_flow
ORDER BY category, id;
```

### 4. Cross-Reference & Identify Ghosts
| Ghost Type | Detection Query |
|------------|-----------------|
| Workspace refs not in AnythingLLM | `money_flow.anythingllm_workspace_ids` array elements NOT IN `workspaces.slug` |
| Agent refs not in Hermes profiles | `money_flow.owning_agent` names NOT IN `/home/successbrian/.hermes/profiles/` |
| Empty workspaces referenced | `workspace_documents` count = 0 but referenced in money_flow |

### 5. Map Workspaces to Revenue Reality
For each workspace, determine:
- **Actual revenue contribution** (check `vw_stream_performance`)
- **Document activity level** (doc count, recency)
- **Business function** (revenue-generating, lead gen, internal tool, pre-launch)
- **Correct stream assignment**

### 6. Clean money_flow
```sql
-- Update reference rows only (adjustment type)
UPDATE money_flow SET
  anythingllm_workspace_ids = ARRAY['actual', 'workspace', 'slugs'],
  owning_agent = 'real-profile (role), real-profile (role)'
WHERE category = 'stream_name' AND transaction_type = 'adjustment';

-- Update transaction rows to match
UPDATE money_flow SET
  anythingllm_workspace_ids = ARRAY['actual', 'workspace', 'slugs'],
  owning_agent = 'real-profile (role), real-profile (role)'
WHERE category = 'stream_name' AND transaction_type != 'adjustment';
```

### 7. Propose Taxonomy Changes
If audit reveals structural issues:
- Junk-drawer streams (too many workspaces, little revenue)
- Pre-launch products polluting revenue streams
- Orphaned workspaces
- Empty workspaces referenced everywhere

Document proposed changes in a taxonomy proposal with migration SQL.

## Key Findings from Aug 23 Audit

### Ghost Workspace References (Fixed)
| Ghost Workspace | Referenced In | Reality |
|-----------------|---------------|---------|
| `ai-appliance` | ai_appliance_value_stream | Doesn't exist |
| `coaching` | ai_appliance_value_stream | Doesn't exist |
| `ai-appliance-customers` | ai_appliance_value_stream | Doesn't exist |
| `dealsdesk-sourcing-intel` | hardware_sourcing_flipping | Doesn't exist |
| `content` | social_media_monetization | Doesn't exist |
| `content-planning` | social_media_monetization | Doesn't exist |
| `affiliate` | affiliate_sales | Doesn't exist (but `affiliate-promotion` does) |
| `seo-optimization` | affiliate_sales | Doesn't exist |
| `oliabo-lead-gen` | affiliate_sales | Doesn't exist |
| `oliabo-monolith` | affiliate_sales | Doesn't exist |

### Ghost Agent References (Fixed)
| Ghost Agent | Referenced In | Reality |
|-------------|---------------|---------|
| `social-media-manager` | social_media_monetization | No Hermes profile |
| `monetization-manager` | affiliate_sales | No Hermes profile |
| `brian (coaching delivery)` | ai_appliance_value_stream | Not a Hermes profile name |
| `content-specialist` | ai_appliance_value_stream, social_media_monetization | No profile (use `monetization-specialist`) |
| `meghan-alpha` | hardware_sourcing_flipping, ai_appliance_value_stream | Profile is `meghan` |
| `dealsdesk (hw)` | ai_appliance_value_stream | Profile is `dealsdesk` |
| `infrastructure-agent` | hardware_sourcing_flipping | Profile is `altair` |
| `oliabo-lead` | affiliate_sales | Profile exists |

### Empty/Problematic Workspaces
| Workspace | Doc Count | Issue | Resolution |
|-----------|-----------|-------|------------|
| `infrastructure-nodes` | 0 | Referenced by all 4 streams | DELETE or populate |
| `personal-finance` | 2 | Not mapped to any stream | Create tracking or new stream |
| `cryptostreemz` | 3 | In affiliate, pre-launch | Move to product_incubation |
| `contactflowcrm` | 3 | In affiliate, pre-launch | Move to product_incubation |
| `trafficstreemz` | 5 | In affiliate, unknown revenue | Investigate or incubate |
| `real-estate` | 4 | In affiliate, lead gen/intel | Move to product_incubation |
| `people-pipeline` | 2 | In affiliate, internal tool | Move to product_incubation |

### Revenue Reality Check
| Stream | Revenue | Actual Source Workspaces |
|--------|---------|-------------------------|
| hardware_sourcing_flipping | $1,215 | dealsdesk, hardware-fleet, agent-ecosystem |
| ai_appliance_value_stream | $1,992 | dealsdesk, agent-ecosystem, content-seo |
| social_media_monetization | $234.56 | content-seo, agent-ecosystem |
| affiliate_sales | $147 | gotbackup (only confirmed) |

## Proposed 5-Stream Taxonomy

1. **hardware_sourcing_flipping** (primary) — $1,215/$525 profit
2. **ai_appliance_value_stream** (primary) — $1,992/$620 profit  
3. **content_audience_monetization** (secondary) — $234.56 (rename from social_media_monetization)
4. **affiliate_partnership_revenue** (support) — $147 (clean: gotbackup, oliabo-campaign, affiliate-promotion only)
5. **product_incubation** (NEW, pre-revenue) — cryptostreemz, contactflowcrm, trafficstreemz, real-estate, people-pipeline

**Graduation rule**: product_incubation → revenue stream on first $1 tracked.

## Migration SQL Template

See `/tmp/taxonomy_proposal.md` for full migration SQL including:
- Adding `product_incubation` to CHECK constraint
- Cleaning affiliate_sales reference row
- Creating product_incubation reference row
- Optional stream renames

## Verification Commands

```bash
# Verify all money_flow workspace refs are live
psql -h 100.118.53.47 -U successbrian -d ecosystem_central -c "
SELECT DISTINCT unnest(anythingllm_workspace_ids) as ws
FROM money_flow
EXCEPT
SELECT slug FROM dblink('dbname=anythingllm', 'SELECT slug FROM workspaces') AS t(slug text);
"

# Verify all owning agents are real profiles
# (manual check against /home/successbrian/.hermes/profiles/)

# Verify vw_stream_performance still works
psql -h 100.118.53.47 -U successbrian -d ecosystem_central -c "SELECT * FROM vw_stream_performance;"
```

## Integration with AnythingLLM Workspace Health

This mapping methodology extends the standard workspace health audit (freshness, orphans, API auth) with **revenue attribution** — answering "which workspace contributes to which money_flow stream, and how much?"

Run this mapping:
- After any new workspace is created
- After any new revenue stream is added
- Quarterly taxonomy review
- Before Android dashboard revenue tab updates