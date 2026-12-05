# Blog Cluster Consolidation Workflow

## When to Consolidate

- Multiple blog clusters cover the same brand/site (e.g., 4 Oliabo entries → 1)
- Sub-topics that belong under a single site (e.g., 7 CampassOrbit entries → 1)
- Generic/unclear topics with no ecosystem connection (e.g., Send Coordinator, Meggsn)
- Topics Brian is not good at or does not care about (e.g., Bundle Scout)
- Duplicate entries with overlapping affiliate programs and SEO phrases

## Consolidation Procedure

### Step 1: Identify the Primary Cluster
Keep the cluster with the highest visitor target or the most comprehensive description.

### Step 2: Move Ideas
```sql
UPDATE blog_manager.ideas SET cluster_id = <primary_id> WHERE cluster_id = <duplicate_id>;
```

### Step 3: Delete the Duplicate
```sql
DELETE FROM blog_manager.topic_clusters WHERE cluster_keyword = '<duplicate_keyword>';
```
**Must be done after moving ideas** — the `ideas.cluster_id` foreign key constraint will block deletion and silently fail (0 rows deleted) if ideas still reference the duplicate.

### Step 4: Regenerate Replacements
For each duplicate removed, generate a genuinely unique blog cluster covering a different ecosystem area or topic angle. Target 100 total clusters.

### Step 5: Verify Count
```sql
SELECT COUNT(*) FROM blog_manager.topic_clusters;
```
Should return 100 after all consolidations.

## Brian's Specific Corrections (Aug 2026)

| Entry | Issue | Resolution |
|-------|-------|------------|
| AegeanVedaFlow (2 entries) | Duplicate — 1 site, not 2 | Consolidated to 1 entry |
| systeme.io (11 entries) | Too many sub-topics | Consolidated to 1 entry |
| Driving Dollars Digest (6 entries) | Too many sub-topics | Consolidated to 1 entry |
| CampassOrbit (7 entries) | Sub-topics of 1 site | Consolidated to 1 entry |
| Oliabo PRIMA Deep Dive | Should be articles under Oliabo Community | Merged into Oliabo Community |
| Oliabo EVOO Deep Dive | Should be articles under Oliabo Community | Merged into Oliabo Community |
| Oliabo EVOO Autoship | Duplicate of Oliabo Community | Removed |
| Bundle Scout | Brian not good at this | Removed |
| Send Coordinator | Generic, no ecosystem connection | Removed |
| Meggsn | Unknown platform, Brian uses WhatsApp | Removed |
| GBU Onboarding | Should be part of Got Backup | Merged into Got Backup |
| Memoryplace | Should be part of Got Backup | Merged into Got Backup |
| Workerbee 1-4 | Generic agent blogs | Consolidated to 1 |
| Mavity + Mavity Zero | Not blog topics — Mavity is a Hermes Agent, not a blog | Remove from blog portfolio entirely |
| ContactFlowCRM (3 entries) | Too many sub-topics | Consolidated to 1 |
| Got Backup (3 entries) | Too many sub-topics | Consolidated to 1 |
| Network Marketing (3 entries) | Too many sub-topics | Consolidated to 1 |
| Millionaire Man Cave (2 entries) | Duplicate | Consolidated to 1 |
| Personal Brand (2 entries) | Duplicate | Consolidated to 1 |
| Vibe Coding (2 entries) | Duplicate | Consolidated to 1 |
| Trading Bot (2 entries) | Duplicate | Consolidated to 1 |
| Le-Vel MyFresh Meals (2 entries) | Duplicate | Consolidated to 1 |
| Hardware entries (5) | No visitor targets, not blog topics | Removed |

## Key Rules

1. **One site = one blog cluster.** Sub-topics become SEO phrases within that cluster, not separate clusters.
2. **Every blog must tie to Brian's ecosystem or his personal journey.** Generic topics with no ecosystem connection are removed.
3. **Ask Brian before adding a new blog cluster.** Don't create blogs for topics Brian hasn't confirmed.
4. **Never delete a cluster before moving its ideas.** The foreign key constraint will silently fail.
5. **Only add genuinely unique clusters.** Check for existing clusters covering the same topic, affiliate program, or ecosystem area before adding new ones.