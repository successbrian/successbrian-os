# Knowledge Bridge Urgency Constraint

When inserting into `altair.knowledge_bridge`, the `urgency` column only accepts three values (check constraint `knowledge_bridge_urgency_check`):

- **routine** — informational updates, status pings
- **important** — things Brian should know but don't require immediate action
- **critical** — fires need attention NOW

**DO NOT USE:** `warn` — it fails with: `violates check constraint "knowledge_bridge_urgency_check"`

The ecosystem-health-scan skill lists severity levels including "WARNING" — those are for human-readable classification, NOT for DB inserts. Map "warning" → `important` when writing to knowledge_bridge.

**Verified:** 2026-09-16, insert with `urgency='warn'` fails; `urgency='important'` succeeds.
