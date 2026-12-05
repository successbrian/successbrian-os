# MSV Enrichment Chart Pattern

## API Endpoint

```
GET /api/v1/leads/enrichment/msv-daily?days=7
```

Returns array of daily MSV enrichment counts:
```json
[
  {"date": "2026-08-18", "enriched_count": 21, "goal_target": 100, "goal_percentage": 21.0},
  {"date": "2026-08-19", "enriched_count": 394, "goal_target": 100, "goal_percentage": 394.0},
  {"date": "2026-08-20", "enriched_count": 444, "goal_target": 100, "goal_percentage": 444.0},
  {"date": "2026-08-21", "enriched_count": 390, "goal_target": 100, "goal_percentage": 390.0},
  {"date": "2026-08-22", "enriched_count": 88, "goal_target": 100, "goal_percentage": 88.0}
]
```

## SQL Query (people_unified.people.tasks)

```sql
SELECT 
    DATE(completed_at) as date,
    COUNT(*) as msv_count,
    100 as goal
FROM people.tasks
WHERE task_type = 'msv_enrich'
  AND status IN ('completed', 'done')
  AND completed_at IS NOT NULL
  AND completed_at >= CURRENT_DATE - INTERVAL '7 days'
GROUP BY DATE(completed_at)
ORDER BY date ASC;
```

## Chart Rendering (Frontend)

```javascript
function renderMsvChart(containerId, data) {
  const container = document.getElementById(containerId);
  if (!container || !data.length) return;
  
  const maxVal = Math.max(...data.map(d => d.enriched_count), 1);
  
  container.innerHTML = data.map(d => {
    const val = d.enriched_count || 0;
    const height = Math.max((val / maxVal) * 100, 2); // min 2% for visibility
    const date = d.date.split('-').slice(1).join('-'); // MM-DD
    return `
      <div class="chart-bar">
        <div class="w-full bar" style="height: ${height}%; background: #3b82f6"></div>
        <div class="chart-label">${date}</div>
        <div class="chart-value">${val}</div>
      </div>
    `;
  }).join('');
}
```

## Visual Design

| Element | Style |
|---------|-------|
| Bar color | Blue gradient (`from-blue-400 to-blue-600`) |
| Bar minimum height | 2% (so 0 values still show) |
| Labels | MM-DD format (e.g., "08-18") |
| Value labels | Numeric count on top of each bar |
| Target line | "Target: 100/day" subtitle |

## Goal

Daily target: **100 MSV enrichments/day**

This is separate from total enrichment goal (100/day for all types combined). MSV is a specific enrichment type that often runs at different volumes.

## API Implementation (main.py)

```python
@app.get("/api/v1/leads/enrichment/msv-daily", response_model=List[models.DailyEnrichmentStat])
async def get_msv_enrichment_daily(
    days: int = Query(7, le=30)
):
    async with db.db.people_unified() as conn:
        query = queries.GET_MSV_ENRICHMENT_DAILY.replace("INTERVAL '7 days'", f"INTERVAL '{days} days'")
        rows = await conn.fetch(query)
        results = []
        for r in rows:
            d = dict(r)
            d['enriched_count'] = d.get('msv_count', 0)
            d['goal_target'] = d.get('goal', 100)
            d['goal_percentage'] = round(d['enriched_count'] / d['goal_target'] * 100, 1) if d['goal_target'] > 0 else 0
            results.append(models.DailyEnrichmentStat(**d))
        return results
```

## Layout Integration

The MSV 7-day chart sits in the **top-right card** of the 2×2 summary grid:

```
[Enriched Today]    [MSV Enrichments (7 Days) ← BAR CHART]
[CEO Decisions]     [Intel Triage]
```

In the simple single-file dashboard (`simple-dashboard.html`):
- Card height: `h-28` (112px)
- Bar color: Blue (`#00d4aa`) — distinct from total enrichment (green/teal)
- Shows numeric value on each bar
- Date labels: MM-DD format

## Verification

```bash
curl -sf https://your-api/api/v1/leads/enrichment/msv-daily | python3 -m json.tool
# Should return 7 days of data with enriched_count field
```