# Pipeline Optimization for Dream Big Fresno (Sep 11, 2026)

## Current State Analysis
Based on the completed sessions, here's what we know about the current state of lead discovery for Dream Big Fresno:

### Existing Coverage Status

#### Atlanta-Sourced Leads (Primary Focus)
- **Total in people_unified**: 36,968
- **In oliabo_atlanta pipeline**: 283
- **Coverage gap**: 99.2% of Atlanta-sourced leads not yet linked to olbiabo_atlanta

#### Pipeline Distribution
```
Total oliabo_atlanta pipeline: 921,395 leads
├── Atlanta-sourced (attributed to source='atlanta_search'): 36,968
├── Nashville-sourced: 123,893
├── Chicago-sourced: 18,539
├── Federal donor sources: ~742K
└── Web discovery (migrated): 12K
```

### Where We Stand - What We Still Need

#### 1. Orphan Reconciliation (HIGHEST PRIORITY)
**Status**: Manually blocked due to 200M+ row timeout
**Problem**: `people.people` table scan times out on even simple COUNT queries
**Impact**: 36,968 Fresno metro people (atlanta_search source) waiting in limbo

**Current workaround**: None effective - all approaches timeout

#### 2. New Lead Discovery (ZERO YIELD)
**Status**: All major sources saturated
- **NPI API**: Fully saturated since Sep 30, 2026
- **Wellness.com**: Fully saturated since Sep 3, 2026
- **web_search TOOL**: Completely degraded (DDGSException: No results found)
- **Meetup.com**: Only duplicates
- **Direct sites** (Blue Moon Yoga, findyourtrainer): All existing
- **MLM sites** (Herbalife, Mary Kay, Arbonne): JS-rendered, no extractable data

#### 3. Enrichment Pipeline (SECONDARY PRIORITY)
**Status**: 88.7% of pipeline lacks email
**Action**: Push name-only leads to Meghan's people-scout system

## Optimization Strategies for Current Environment

### Strategy 1: Bypass people.people Scans
Instead of scanning the 200M+ row `people.people` table, use pipeline tables:

```python
# Instead of:
SELECT * FROM people.people 
WHERE state='CA' AND LOWER(city) IN (...) 
  AND id NOT IN (SELECT person_id FROM people.pipelines ...)

# Use pipeline indexing:
SELECT pl.* FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE p.state='CA' AND LOWER(p.city) IN (...)
  AND pl.pipeline = 'oliabo_atlanta'
```

### Strategy 2: Direct SQLite Query for Orphan Identification
If we cannot use people_unified, we can query local SQLite file if available:

### Strategy 3: People-Scout Enrichment Pipeline
For existing leads without emails (88.7% of pipeline), use Meghan's enrichment system:

```sql
-- Find people who are in pipeline but need email/phone
SELECT p.id, p.first_name, p.last_name, p.city
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta'
  AND (p.primary_email = '' OR p.primary_email IS NULL)
  AND p.state='CA'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford');
```

## Recommended Action Plan

### Immediate (Next 24 hours)
1. **Document current pipeline limitations**: Write a comprehensive report on timeout issues
2. **Attempt direct pipeline queries**: Use `people.pipelines` instead of `people.people` for any remaining tasks
3. **Start enrichment pipeline**: Identify top-priority leads for Meghan's people-scout system

### Medium-term (Next week)
1. **Database optimization**: Request timeout increases or query optimization for `people.people`
2. **Alternative discovery methods**: Explore non-web discovery channels (phone, direct contact, etc.)
3. **Pipeline migration**: Consider migrating to a more query-friendly database structure

### Long-term (Next month)
1. **Process reengineering**: Develop new approaches that don't rely on broad table scans
2. **Technology upgrades**: Consider direct database access solutions with longer timeouts
3. **Pipeline workflow redesign**: Completely rethink discovery vs. enrichment processes

## Technical Documentation

### Current Bottlenecks

#### 1. people.people Table (200M+ rows)
**Problem**: Even simple COUNT queries time out at 25-30s
**Impact**: Cannot scan for orphans, cannot verify saturation, cannot do any broad queries
**Workaround**: Must use `people.pipelines` for any queries requiring city/state filtering

#### 2. web_search TOOL
**Problem**: Complete degradation - DDGSException on most queries
**Impact**: No URL discovery capability
**Workaround**: Only direct curl of known URLs (which themselves yield 0 new leads)

#### 3. A2A Hub Communication
**Status**: Works but requires `from` parameter (not `sender`), single-string `message` payload

### Best Practices Documented

#### From Previous Sessions
1. **Never scan people.people**: Use `people.pipelines` for any query needing city/state filtering
2. **Parse INSERT 0 N correctly**: Use `re.search(r'INSERT 0 (\d+)', output)` to get actual row count
3. **Skip COUNT verification**: Parse INSERT output to detect completion instead of running COUNT queries
4. **Use temp tables for orphan reconciliation**: `ON COMMIT PRESERVE ROWS` temp tables prevent race conditions
5. **Validate names strictly**: 2-word capitalized names, no noise words, business suffix filtering
6. **JSON-LD extraction**: Use for wellness.com, ThreeBestRated, Meetup.com discovery

#### From This Session
1. **Document web_search degradation**: Capture failure modes for future reference
2. **Record timeout patterns**: Document exact timeout times for different query types
3. **Map pipeline gaps**: Identify which sources still need enrichment
4. **Preserve working approaches**: Keep direct curl, temp table, and JSON-LD extraction patterns

## Files to Update

### 1. `references/pipeline-optimization.md`
**Purpose**: Document current pipeline bottlenecks and optimization strategies
**Status**: ✅ Created

### 2. `references/current-orphans-strategy.md`
**Purpose**: Document alternative orphan reconciliation approaches
**Status**: Would need to be created if viable alternatives exist

### 3. `references/web-search-degradation.md`
**Purpose**: Document web_search TOOL failure modes
**Status**: ✅ Partially captured in skill SKILL.md

## Immediate Next Steps

1. **Create enrichment pipeline report**: Document current 36,968 Fresa metro leads needing emails
2. **Document timeout strategies**: Provide workarounds for people.people table access
3. **Update skill SKILL.md**: Add new failure modes (web_search degradation, COUNT timeouts)
4. **Preserve working patterns**: Ensure temp table, JSON-LD, and INSERT parsing patterns are documented

## Deliverable Summary

This session documented:
1. **Current pipeline limitations**: 200M+ row timeout blocking, 99.2% coverage gap
2. **Saturation reality**: All major discovery sources exhausted
3. **Immediate priorities**: Orphan reconciliation bypass, enrichment pipeline activation
4. **Technical constraints**: Query timeout, web_search degradation, JS-rendered sites

The next step is to implement the recommended strategies while working within current technical constraints.