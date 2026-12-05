# Business Credit Scout Execution Strategy

## Optimal Workflow for Cron Executions

Based on observed yields and system behavior, the following execution sequence maximizes prospect quality while minimizing resource consumption:

### Phase 1: GitHub Cache Harvest (Primary - Zero Cost)
```bash
python3 credit_scout_followup_harvest.py 10 '/tmp/bizcredit_repos46' '/tmp/bizcredit_repos_fresh'
```

**Why first?**
- Zero API costs (uses existing `.git` directories)
- Highest yield of grade-3 founder prospects
- Processes all cached clones regardless of MAX_INSERT limit
- Typical yield: 8-12 high-quality leads per run

### Phase 2: Targeted Fresh Mining (Supplemental)
If additional leads needed after cache harvest:
```bash
# For new vertical exploration
python3 credit_scout_github_bank*.py [bank_number]
```

### Phase 3: HN API Scavenging (Supplemental - Low Yield)
```bash
python3 credit_scout_hn.py
```

**Expected yield:** 0-3 leads (HN saturation confirmed ~0.2% as of Sep 2026)

## Cache Directory Strategy

### Effective Cache Combinations
- **Infrastructure + Business Apps**: Mix `/tmp/bizcredit_repos46` (infra/security) with `/tmp/bizcredit_repos_fresh` (SaaS/business) for diverse founder types
- **Vertical-specific**: Target specific cached banks known for desired founder profiles (e.g., MSP/IT-service banks for technical founders)
- **Freshness check**: Prefer caches <7 days old for optimal signal recency

### Yield Optimization
The `credit_scout_followup_harvest.py` script:
1. Processes ALL valid emails from cached repos (not limited by MAX_INSERT)
2. Applies founder_grade() gate (grade>=2 for insertion)
3. Inserts only the top-N by grade after full processing
4. **Increasing MAX_INSERT has minimal performance cost** when caches are productive

## Validation Notes
- Always verify inserts via `JOIN people.emails` to ensure email linkage
- Check for organization emails (e.g., @stjude.org) - may indicate employee vs founder
- Personal domains with surnames (e.g., @hagander.net) indicate strongest founder signal (grade=3)