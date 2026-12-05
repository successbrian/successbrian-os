# Priority Enrichment Allocation

## Random 66/34 Split Pattern

For splitting leads between MN and DrJerryZoom enrichment pools:

### Pool Management
```
MN Pool:       Pulls 100 leads (state='MN', full_name + email required)
               66 randomly selected get high_priority flag

DrJerryZoom:   Pulls 100 leads (full_name + email required)  
               34 randomly selected get high_priority flag
```

### Tag Schema
```
mn_leads       - Assigned to Minnesota state prospects
high_priority  - Signals priority processing (applied randomly within each pool)
drjerryzoom   - Assigned to DrJerryZoom leads

Priority enrichment scripts ORDER BY CASE WHEN 'high_priority' = ANY(tags) THEN 0 ELSE 1 END
```

### Implementation
```python
import subprocess, random

def count_tag(tag):
    r = subprocess.run(["psql", "-d", "people_unified", "-t", "-A", "-c", 
        f"SELECT COUNT(*) FROM people.people WHERE '{tag}' = ANY(tags);"], timeout=60)
    return int(r.stdout.strip() or 0)

def get_ids(sql):
    r = subprocess.run(["psql", "-d", "people_unified", "-t", "-A", "-c", sql],
        capture_output=True, text=True, timeout=120)
    return [int(l) for l in r.stdout.strip().split('\n') if l.strip().isdigit()]

def apply_tags_batch(ids, tags):
    id_list = ','.join(map(str, ids))
    tags_str = ','.join(f"'{t}'" for t in tags)
    subprocess.run(["psql", "-d", "people_unified", "-c",
        f"UPDATE people.people SET tags = COALESCE(tags, '{{}}') || ARRAY[{tags_str}] WHERE id IN ({id_list});"],
        capture_output=True, timeout=60)

# Run when high_priority count drops below ~20
mn_ids = get_ids("SELECT DISTINCT p.id FROM people.people p JOIN people.emails e ON e.person_id = p.id WHERE p.state = 'MN' AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL AND e.email IS NOT NULL AND NOT 'mn_leads' = ANY(p.tags) LIMIT 100;")
if mn_ids:
    random.shuffle(mn_ids)
    apply_tags_batch(mn_ids, ['high_priority', 'mn_leads'])
```

### Processing Scripts
- `overnight-enrichment.py` - Processes mn_leads and geo:edina_25mi prospects, high_priority first
- `drjerry-enrichment.py` - Processes drjerryzoom prospects, high_priority first

### Locations
- `/home/unified_people_pipeline/scripts/priority-allocator.py` - Pool manager
- `/home/unified_people_pipeline/scripts/overnight-enrichment.py` - MN processor
- `/home/unified_people_pipeline/scripts/drjerry-enrichment.py` - DrJerryZoom processor