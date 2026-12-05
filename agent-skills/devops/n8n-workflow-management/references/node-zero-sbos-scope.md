# Node Zero n8n and SBOS Scope

## Host identity

Node Zero is `srv1485029`, a Hostinger VPS at `100.118.196.66`. Alpha SBOS is a separate machine at `100.118.53.47`. Never treat them as aliases or deploy an n8n instance to Alpha when Node Zero is the designated host.

## Node Zero n8n runtime

Node Zero has one bare-metal, systemd-managed n8n instance:

- Service: `n8n.service`
- Address: `100.118.196.66:5678`
- Database: `/root/.n8n/database.sqlite`
- State: bare-metal systemd + SQLite, not Docker and not Postgres
- Do not create duplicate n8n containers or point Node Zero documentation at Alpha SBOS architecture

Verify runtime identity before workflow deployment:

```bash
ssh root@100.118.196.66 'hostname; systemctl is-active n8n.service; systemctl is-enabled n8n.service; test -f /root/.n8n/database.sqlite'
```

## SBOS authority boundary

The SBOS initiative hierarchy lives in `ecosystem_central` on Alpha SBOS (`public.initiatives`, `public.goals`, `public.graph_nodes`, `public.graph_edges`). Node Zero's n8n SQLite database is workflow state, not the SBOS initiative registry.

When creating an SBOS initiative, verify the live Alpha schema and existing records first. Use `public.initiatives`, `public.goals`, and graph nodes/edges only after confirming the columns and constraints. Goal status values are `active`, `completed`, `cancelled`, or `blocked`; `planning` is not valid in the current schema.

## Scope model

- Core enrichment operations (MSV, Vera) remain under the Operations initiative.
- `N8N Automations` is a finite, temporary initiative for short-term special-circumstance enrichment work.
- `MSV Queue Manager - Redis Replacement` belongs to N8N Automations because its immediate goal is reactivating/documenting that automation replacement path, not operating the core enrichment pipeline.
- Graph the relationship as: Operations -> N8N Automations -> MSV Queue Manager.

## Verification checklist

1. Confirm Node Zero hostname, service state, port, and SQLite database.
2. Confirm there is exactly one n8n instance and no duplicate Docker deployment.
3. On Alpha SBOS, query existing initiatives/goals to avoid duplicates.
4. Insert the finite initiative, then the active high-priority goal with the correct `initiative_id`.
5. Insert matching graph nodes and `feeds` edges.
6. Read back the initiative, goal, and graph edges before reporting completion.
