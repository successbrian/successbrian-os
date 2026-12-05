# Serendipity Pipeline False Positive Detection and Fix (Session 2026-09-20)

## Issue Summary
During Round 1 execution for HN+GitHub Hybrid Sourcing (dig #57), the mini_deep_dig_runner pipeline produced incorrect findings due to multi_source_intel misclassification:

- Topic misclassified as "ecommerce" instead of "prospecting methodology"
- Generated irrelevant content (Teleport, QuestDB, recursion) instead of HN+GitHub specifics
- Stored incorrect findings in research_insights table

## Root Causes Identified
1. **Misclassification**: Multi-source intelligence tool incorrectly categorized HN+GitHub Hybrid Sourcing as ecommerce
2. **False Positive Findings**: Generated generic AI model outputs instead of actual prospecting methodology details
3. **Pipeline Health**: Despite active research, pipeline appeared idle due to irrelevant data generation

## Detection Protocol (Add to Pipeline Health Check)
Add this SQL query to verify findings quality BEFORE storing in DB:

```sql
SELECT 
  COUNT(*) as total_findings,
  COUNT(CASE WHEN key_findings ILIKE '%is a chemical element%' THEN 1 END) as definitional_findings,
  COUNT(CASE WHEN key_findings ILIKE '%is a specialized electronic circuit%' THEN 1 END) as tech_definition_findings,
  COUNT(CASE WHEN key_findings ILIKE '%is the process by which living organisms%' THEN 1 END) as biological_process_findings,
  COUNT(CASE WHEN key_findings NOT LIKE '%is a%' AND key_findings NOT LIKE '%is the process%' AND key_findings NOT LIKE '%is the%') AS substantive_findings
FROM altair.mini_deep_dig_rounds
WHERE dig_id = 57;
```

## Detection Threshold
- **Critical**: ≥ 50% definitional/keyword-style findings (any combination of above patterns)
- **Warning**: ≥ 50% definitional findings with revenue_potential = 'none'
- **Healthy**: ≥ 75% substantive findings with revenue_potential ≠ 'none'

## Fix Protocol
1. **Immediate**: Add content-quality gate in mini_deep_dig_runner.py before finalizing digs
2. **Model-level**: Replace qwen2.5:7b with domain-specific LLM or add validation round using Gemini/Grok
3. **Pipeline**: Add pre-validation step in ecosystem_integration.py to check for definitional patterns
4. **Monitor**: Add false-positive rate metric to daily pipeline health report

## Fix Implementation Example
```python
def validate_findings(key_findings: List[str], findings_summary: str) -> bool:
    """Validate that findings contain substantive intelligence, not just definitions"""
    definitional_patterns = [
        'is a chemical element',
        'is a specialized electronic circuit',
        'is the process by which living organisms',
        'X is a',
        'X is a',
        'X is the'
    ]
    
    # Check for definitional patterns
    has_definitional_content = any(pattern in finding.lower() for finding in key_findings 
                                 for pattern in definitional_patterns)
    
    # Check for substantive content (numbers, proper nouns, specific terms)
    has_substantive_content = any(
        re.search(r'\$\d+|[A-Z][a-z]+[-\s]?[A-Z][a-z]+|BLM|HN|GitHub|Nevada|Yuma|Tonopah', 
                  finding) 
        for finding in key_findings
    )
    
    return not (has_definitional_content and not has_substantive_content)
```

## Verification Steps
1. Run detection query on all completed digs for last 7 days
2. Check if revenue_potential = 'none' for digs with definitional findings
3. Verify no definitional patterns appear in key_findings for high-priority captures (priority ≥ 8)
4. Confirm all high-priority captures (priority ≥ 8) have revenue_potential != 'none'

## Session-Specific Notes
- This session demonstrated failure of the multi_source_intel classification system
- The extractor was functioning correctly (using LLM) but the topic classification was wrong
- The fix requires both classification improvement AND content validation
- The session proved that pipeline health checks must include content validation, not just capture status

## Related Skills
- serendipity-pipeline-verification (for orphaned capture detection)
- serendipity-ecosystem-integration (for integration verification)
- mini_deep_dig_runner.py (for execution workflow understanding)
- knowledge-lookup (for cross-referencing findings)

## Related Files
- `references/false-positive-detection.md` (expands on this issue)
- `scripts/mini_deep_dig_runner.py` (contains the validation logic to implement)
- `devops/serendipity-pipeline-maintenance/SKILL.md` (already contains health check workflow)