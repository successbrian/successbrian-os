# Blog Cluster Refinement — Session Detail

## Session Context

This reference captures the blog cluster refinement process used during the August 2, 2026 session. It documents the systematic top-down refinement workflow, duplicate detection patterns, and business model corrections discovered during the session.

## Systematic Top-Down Refinement

Brian's preferred approach for refining the 100-blog list:

1. Present 2-3 entries at a time for review
2. Show clear distinctions between similar entries
3. Identify duplicates and overlaps
4. Merge sub-topics into parent blogs (not separate clusters)
5. Remove duplicates and low-quality entries
6. Generate genuinely unique replacements
7. Verify total count remains at 100

## Duplicate Detection Patterns

**Common duplicate patterns found in this session:**

| Pattern | Example | Fix |
|---------|---------|-----|
| Same brand, different keywords | "Oliabo Community" vs "Oliabo Leadership" vs "Oliabo Prima Autoship" | Keep one, merge others as sub-topics |
| Same concept, different names | "All In Club" vs "AegeanVedaFlow" | Merge into AegeanVedaFlow (the actual site) |
| Sub-topic as separate blog | "CampassOrbit Housing", "CampassOrbit Jobs" | Merge into CampassOrbit parent blog |
| Overlapping affiliates + descriptions | "Neumi Glutathione" x4 entries | Keep one comprehensive entry |
| Generic/unclear entries | "Send Coordinator", "Meggsn" | Remove or merge into appropriate blog |
| Hardware entries without visitor targets | "Decommissioned Enterprise Gear", "Unified Memory & Mini PCs" | Remove (no clear blog purpose) |

## Business Model Corrections

These corrections were applied during the session and must be maintained:

### AegeanVedaFlow.com
- **ONE site**, not two
- Community website for Oliabo/Neumi/Got Backup members
- $30/mo for serious membership (prima autoship + 2 EVOO, 2 nutriswish, Got Backup)
- Free affiliate program available with limited pay
- Glutathione focus: Neumi nutriswish provides it, Oliabo prima makes it stronger
- Also covers Google Pixel phones/watches and other affiliate products

### systeme.io
- **ONE site**, not two
- All-in MLM CRM platform

### Driving Dollars Digest
- **ONE site**, not multiple
- Personal finance: stocks, options, covered calls, forex, real estate liens

### Oliabo
- ONE blog cluster with sub-topics as ideas (not separate blogs)
- Sub-topics: PRIMA, EVOO, Flex, Viso Luxe, business opportunity, company leaders, Dr Jerry Zoom, community testimonials, wellness line, Lidy Edina

### Got Backup / Le-Val / Neumi
- Each gets ONE blog cluster with sub-topics as ideas

## Consolidation Process

Before deleting a cluster:
1. Check if it has ideas attached (foreign key constraint on `ideas.cluster_id`)
2. Delete ideas first, then the cluster
3. Or update ideas to point to the surviving cluster
4. Verify total count after each operation

## Key Commands

```bash
# List all clusters
python3 /home/successbrian/.local/bin/blog_manager.py clusters

# Check cluster count
sudo -u postgres psql -d ecosystem_central -t -A -c "SELECT COUNT(*) FROM blog_manager.topic_clusters;"

# Check ideas count
sudo -u postgres psql -d ecosystem_central -t -A -c "SELECT COUNT(*) FROM blog_manager.ideas;"

# Find duplicates by keyword pattern
sudo -u postgres psql -d ecosystem_central -t -A -F "|" -c "SELECT cluster_name, cluster_keyword FROM blog_manager.topic_clusters WHERE cluster_keyword LIKE '%pattern%';"

# Delete a cluster (after removing its ideas)
sudo -u postgres psql -d ecosystem_central -c "DELETE FROM blog_manager.ideas WHERE cluster_id = (SELECT id FROM blog_manager.topic_clusters WHERE cluster_keyword = 'target-keyword'); DELETE FROM blog_manager.topic_clusters WHERE cluster_keyword = 'target-keyword';"
```

## Session Date

August 2, 2026