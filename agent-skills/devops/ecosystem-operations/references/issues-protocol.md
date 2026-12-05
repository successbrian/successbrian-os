# Issues Table Protocol — altair.issues + SBOS Linking

**Established:** Sep 12, 2026
**Author:** Altair (via Brian directive)

## Protocol

Every ecosystem deep dig creates entries in `altair.issues` for discovered problems.

### 1. Log New Issue

```sql
INSERT INTO altair.issues (issue_id, title, description, priority, tier_label, 
  source_huddle, revenue_impact, status, owner, brian_decision_needed)
VALUES ('I-XX', 'Title', 'Description', 'T1-T4', 'domain', 
  'source-huddle', 'impact', 'open', 'owner', true/false);
```

Fields:
- `issue_id` — Auto-generated format `I-XX` (sequential)
- `priority` — `T1` (critical), `T2` (high), `T3` (medium), `T4` (low)
- `tier_label` — Domain: `infrastructure`, `enrichment`, `governance`, `oliabo`, `revenue`, `content`
- `source_huddle` — Origin: e.g., `Sep12-deep-dig`, `daily-huddle`, `cron-alert`
- `revenue_impact` — Human-readable: `Critical - 1,155 leads stuck`, `High - blocks gateway`
- `brian_decision_needed` — `true` if Brian must decide, `false` if agent can resolve

### 2. Create Linked SBOS Task

```sql
INSERT INTO successbrian_os.tasks (title, description, goal_id, project_id, 
  priority, status, assigned_to, assigned_by)
VALUES ('TASK LINKED TO I-XX: [action]', 
  'Linked to altair.issues I-XX. [details]',
  1, 1, 'high', 'pending', 'altair', 'altair');
```

Naming convention: `TASK LINKED TO I-XX: [brief action]`

### 3. Write to Second Brain

```sql
INSERT INTO altair.second_brain (topic, category, content, confidence, source, 
  verification, expires_at, tags, session_id)
VALUES ('Issue I-XX discovered', 'domain', 'Full description...', 'high', 
  'terminal: deep dig Sep 12 2026', 'direct_query', '2026-09-25', 
  '{tag1,tag2}', 'session-sep12-XX');
```

### 4. Permission Fix (if needed)

If `successbrian` lacks insert permission on `altair.issues`:

```sql
GRANT ALL ON SCHEMA altair TO successbrian;
GRANT USAGE ON SEQUENCE altair.issues_id_seq TO successbrian;
```

### 5. Exclusions (NEVER log as issues)

- DeepSeek API balance negative/zero — standard fallback chain exists
- Any provider where free model fallbacks are configured — expected ops

### 6. Verification

```bash
# Count open issues
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "SELECT count(*) FROM altair.issues WHERE status='open'"

# List linked tasks
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "SELECT id, title FROM successbrian_os.tasks WHERE title LIKE '%LINKED TO I-%'"
```