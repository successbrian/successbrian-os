# Skill: search-engine-health-monitor
# Monitors SearXNG and DuckDuckGo availability and attempts automatic fixes
# Part of SBOS autonomous monitoring system

name: search-engine-health-monitor
description: Monitors search engine health (SearXNG, DuckDuckGo) and attempts auto-fixes for common issues
category: devops
trigger: Run as part of sbos-autonomous-monitor or as standalone cron (every 15-30 min)
version: 1.0.0
author: Altair (updated based on Brian's requirement for self-healing ecosystem)

## Problem Statement
SearXNG and DuckDuckGo instances frequently experience issues:
- Rate limiting (429 errors)
- HTML structure changes breaking parsers
- Service downtime
- Network connectivity issues
- CAPTCHA challenges

These issues break the AI Agency prospecting pipeline and other intelligence gathering systems.
Instead of manual intervention, SBOS should automatically detect, diagnose, and fix these issues.

## Health Checks Performed
1. **Endpoint Availability**: Test if SearXNG and DDG endpoints respond
2. **Response Validation**: Verify responses contain expected data structure
3. **Rate Limit Detection**: Check for 429 responses and implement backoff
4. **HTML Structure Validation**: Ensure parsing logic still works
5. **Alternative Instance Testing**: Test backup SearXNG instances if primary fails
6. **Fallback Mechanism Verification**: Confirm DuckDuckGo works when SearXNG fails

## Auto-Fix Procedures
When issues are detected:
1. **Rate Limit (429)**: 
   - Implement exponential backoff
   - Rotate user agents
   - Switch to alternative SearXNG instances
   - Increase request delays
2. **HTML Structure Changes**:
   - Update parsing selectors in affected scripts
   - Fallback to more generic parsing methods
   - Log changes needed for manual review
3. **Service Downtime**:
   - Switch to backup search instances
   - Alert if all instances fail
   - Queue requests for retry when service recovers
4. **Network Issues**:
   - Check DNS resolution
   - Test alternative DNS servers
   - Verify proxy/VPN connectivity if used
5. **CAPTCHA Challenges**:
   - Detect CAPTCHA pages
   - Increase delays significantly
   - Rotate IP/user agent combinations
   - Fallback to paid APIs if configured

## Implementation Details
This skill provides functions that can be called by:
- sbos-autonomous-monitor (as one of its 6 health checks)
- Standalone cron job
- Manual health checks

Key functions:
- `check_searxng_health()` - Tests primary SearXNG instance
- `check_ddg_health()` - Tests DuckDuckGo HTML endpoint
- `test_search_parsing()` - Verifies we can still extract company names
- `attempt_auto_fix(issue_type)` - Applies known fixes
- `log_health_status()` - Records results for trending/alerting
- `get_fallback_instances()` - Returns list of backup SearXNG URLs

## Integration with SBOS
To add to sbos-autonomous-monitor:
1. Add this skill to the monitor's health check rotation
2. Configure check frequency (recommend every 15-30 minutes)
3. Set up alerting for persistent failures (>3 consecutive failures)
4. Integrate with existing notification systems (Telegram, email, AnythingLLM)

## Configuration
- Primary SearXNG: https://searx.be (or self-hosted instance)
- Backup instances: List of public SearXNG instances
- DDG endpoint: https://html.duckduckgo.com/html/
- Timeout: 10 seconds per request
- Max retries: 3 with exponential backoff
- User agent rotation: Set of realistic browser signatures

## Success Criteria
- Search engine health check runs without manual intervention
- Automatic fixes applied for common, recoverable issues
- Clear alerts issued when manual intervention is needed
- Zero downtime for dependent pipelines (AI Agency, intel gathering, etc.)
- Comprehensive logging of all health check attempts and outcomes

## References
- /home/successbrian/.hermes/profiles/altair/scripts/enrich_with_searxng.sh
- /home/successbrian/.hermes/profiles/altair/scripts/discover_companies_fixed.py
- devops/sbos-autonomous-monitor.md
- devops/service-health-check-patterns.md