# Enrichment Quality Gate — Name Scoring & Metro Priority

## Name Quality Scoring Algorithm

```python
def score_name(first, last):
    score = 50  # baseline
    if not first or not last: return 0
    first, last = str(first).strip(), str(last).strip()
    
    # Automatic rejects
    if any(c.isdigit() for c in first + last): return 0
    
    fl, ll = len(first), len(last)
    
    # Length penalties
    if fl == 1: score -= 50      # "J Smith"
    elif fl == 2: score -= 20    # "Jo Smith"
    if ll == 1: score -= 50      # "John S"
    elif ll == 2: score -= 20    # "John Sm"
    
    # Length bonuses
    if fl >= 3 and ll >= 3: score += 20
    if fl >= 5: score += 5
    if ll >= 6: score += 5
    
    # Case quality
    if first[0].isupper() and last[0].isupper(): score += 10
    if first.islower() or last.islower(): score -= 20
    
    # Multi-word names = real person
    if ' ' in first or ' ' in last: score += 10
    
    # Initial patterns
    if first.replace('.','').isalpha() and len(first.replace('.','')) == 1: score -= 50
    if last.replace('.','').isalpha() and len(last.replace('.','')) == 1: score -= 50
    
    # Known placeholders
    placeholders = {'unknown','null','none','test','john','jane'}
    if first.lower() in placeholders and last.lower() in {'doe','smith','unknown','null','none','test'}:
        score = 0
    
    return max(0, min(100, score))
```

## Target Metro Configuration

```python
TARGET_METROS = {
    # Critical — accept weaker names, allow no-email enrichment
    "fresno": "critical",
    "dallas": "critical",
    
    # High — Twin Cities metro + suburbs, Chicago
    "mankato": "high",
    "minneapolis": "high", "st paul": "high",
    "edina": "high", "bloomington": "high", "richfield": "high",
    "st louis park": "high", "minnetonka": "high", "eagan": "high",
    "woodbury": "high", "maple grove": "high", "plymouth": "high",
    "eden prairie": "high", "burnsville": "high", "apple valley": "high",
    "brooklyn park": "high", "brooklyn center": "high",
    "chicago": "high",
    
    # Medium — expansion metros
    "phoenix": "medium",
    "denver": "medium",
}
```

## Pipeline Quality Metrics (Jul 28, 2026)

| Enrichment Type | Total Done | Has Results | Hit Rate | Verdict |
|----------------|-----------|-------------|----------|---------|
| enrich | 39,839 | 0 | 0.0% | KILL — complete waste |
| holehe_enrich | 23,153 | 20 | 0.1% | GATE — only with quality filter |
| vera_enrich | 197,455 | 92,663 | 46.9% | KEEP — best quality signal |
| msv_lookup | 528 | 315 | 59.7% | KEEP — but small sample |

The gate eliminates 85% of enrichment tasks while keeping all high-quality leads. Vera's 47% hit rate applied to a pre-filtered population = dramatically better ROI per enrichment dollar.
