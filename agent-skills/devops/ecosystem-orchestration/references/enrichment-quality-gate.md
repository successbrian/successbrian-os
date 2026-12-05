# Enrichment Quality Gate Pattern

## Problem
Enrichment pipeline processes ALL discovered people indiscriminately. 99% of holehe enrichment finds nothing because names are partial/placeholder. 0% of generic "enrich" tasks yield results. Workers can't keep up with the flood.

## Solution: Pre-Enrichment Quality Gate

### 1. Name Quality Scoring (0-100)
- Single character names: -50 (e.g., "J Smith", "John D")
- Names with numbers: automatic 0
- Both first AND last > 3 chars: +20
- Title case: +10
- Multi-word names: +10
- Known placeholders (John Doe, Test User, Unknown Null): automatic 0

### 2. Metro-Adjusted Thresholds
- Critical metros (Fresno, Dallas): score ≥ 40
- High metros (Twin Cities suburbs, Chicago, Mankato): score ≥ 50
- Medium metros (Phoenix, Denver): score ≥ 60
- Normal metros (everywhere else): score ≥ 70

### 3. Additional Gates
- Has email? Required except for strong names (score ≥ 80) in critical/high metros
- Already enriched? Skip duplicate
- Vera hits = 0 AND name score < 60? Skip (no digital footprint likely)

### 4. Rejection → Intel Capture
Everything rejected by the gate goes to the intel inbox, not /dev/null.

### Results
- 85% volume reduction on real pipeline data
- 0.1% hit rate → 50%+ expected after filtering
- 5,370 tasks/hr → ~800 quality tasks/hr

### Implementation
Scripts: /home/successbrian/scripts/enrichment_quality_gate.py
Tables: ecosystem_central.public.intel_inbox
Goals: 193, 194, 198 (wiring goals)
