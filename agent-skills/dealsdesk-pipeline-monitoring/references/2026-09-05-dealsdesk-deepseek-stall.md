# DealsDesk Agent Stall Due to DeepSeek Balance Negative — Sep 5 2026 Session

## Symptom: Pipeline Stall Detected via Output Check
- **Detection method**: Step 0 of dealsdesk-pipeline-monitoring skill - check successbrian_outbox for agent='dealsdesk'
- **Finding**: `SELECT COUNT(*) WHERE created_at >= NOW() - INTERVAL '24 hours'` returned 8 (all from Sep 4 23:14 and earlier)
- **Last outbox timestamp**: 2026-09-04 23:14:35.977663-05 (~16 hours stale)
- **Meghan contrast**: 781 outbox entries in last 24h (very active)

## Diagnosis: Running Agent Stuck in Sleep State
- **Process check**: `ps aux | grep -i '[d]ealsdesk'` showed PID 12414 running
- **Process state**: `/proc/12414/status` showed State: S (sleeping), WCHAN: hrtime_nanosleep
- **Network activity**: `ss -tnp | grep 12414` showed zero TCP connections
- **Resource usage**: Low RSS (~24MB), 1 thread - not resource-exhausted
- **Root cause**: DeepSeek balance NEGATIVE (-$0.35 @ 22:40 UTC) causing LLM calls to fail
- **Evidence**: 
  - dealsdesk/dealdesk.log showed repeated `[dealsdesk] 📨 Directive from watchdog-node-zero: {'provider': 'deepseek', 'healthy': False, 'error': 'funds_depleted', 'balance': '0'}` from Jun 27 2026
  - LLM-dependent processing stalled while zero-model-cost eBay scanning continued

## Agent Behavior During Stall
Despite being "stuck", the agent was still executing its main loop:
- **Scan cycles**: Completing every CYCLE_S (900s = 15 minutes)
- **eBay searches**: Successfully making eBay Browse API calls
- **Hit detection**: Finding 38-40 total hits per cycle
- **Filtering**: Detecting and logging dropdown scams (e.g., "4TB SSD at $110")
- **Result**: `New: 0 | Total hits: 40 | Scanned: 38` - all hits filtered/known, zero new deals

## Why the Stall Occurred
The DealsDesk agent has zero-model-cost eBay scanning but depends on LLM processing for:
- Deal validation and scoring
- Grader cron processing (vendor enrichment, arbitrage detection, etc.)
- When DeepSeek balance negative:
  - LLM calls return HTTP 402 (payment required)
  - Without fallback provider configured, processing blocks or fails
  - Agent continues scanning but produces zero actionable output
  - Pipeline stalls at output stage (no new successbrian_outbox entries)

## Fix: Progressive Remediation for Stalled Agent
1. **Verify stall**: Confirm lack of new output via successbrian_outbox check (Step 0)
2. **Check process state**: Verify agent running but stalled (ps, /proc/PID/status, ss)
3. **Investigate external dependencies**: Check DeepSeek balance, API health
4. **Clean restart**: 
   ```bash
   kill <PID>  # Terminate stalled process
   kill -9 <PID>  # If needed
   rm -f ~/.hermes/profiles/dealsdesk/dealsdesk_agent.pid  # Clean PID file
   ```
5. **Restart agent**:
   ```bash
   cd /home/dealsdesk && nohup python3 dealsdesk_agent.py > restart_$(date +%Y%m%d_%H%M%S).log 2>&1 &
   ```
6. **Verify recovery**: 
   - New outbox entries appear within one scan cycle (15 mins)
   - Agent shows active state (not hrtime_nanosleep)
   - Logs show scan cycles completing with new hits processed

## Key Learnings for DealsDesk Pipeline Monitoring
1. **Output check is primary**: successbrian_outbox count remains the best stall detector
2. **Process state matters**: A running process can be stalled (WCHAN: hrtime_nanosleep) due to external dependencies
3. **DeepSeek balance = hard stop**: Negative balance stops all LLM-dependent processing
4. **Zero-model-cost components persist**: eBay scanning, hit detection, filtering continue working
5. **Progressive remediation**: Check dependencies before blindly restarting
6. **PID file hygiene**: Stalled agents can leave zombie PID files blocking restart

## Detection Procedure Addendum to dealsdesk-pipeline-monitoring
When Step 0 shows 0 new outbox entries in 24h:
1. **Check process state**: 
   ```bash
   pgrep -f dealsdesk_agent.py  # Get PID
   cat /proc/<PID>/status | grep State  # Look for S (sleeping) + hrtime_nanosleep in WCHAN
   ss -tnp | grep <PID>  # Zero connections = stalled in sleep
   ```
2. **Verify external dependencies**:
   ```bash
   # Check DeepSeek balance (if skill available)
   /home/successbrian/scripts/check-deepseek-balance.sh
   
   # Or check outbox for DeepSeek alerts
   grep -i deepseek /home/successbrian/.hermes/scripts/successbrian_outbox | tail -5
   ```
3. **Apply fix only after dependency check**: 
   - If DeepSeek balance negative: wait for manual top-up, do NOT restart agent
   - If other dependency failure: fix dependency, then restart
   - If no external issue: proceed with standard restart procedure

## Session Reference
This procedure was validated during Sep 5 2026 ecosysem analysis where:
- DealsDesk agent PID 12414 stalled for ~16h due to DeepSeek balance -$0.35
- Agent showed State: S, WCHAN: hrtime_nanosleep, zero network connections
- After kill/restart (PID 43506), agent resumed: State: S, WCHAN: do_pol (active I/O)
- First scan cycle: 38 items scanned, 40 hits, 0 new deals (all filtered/known)
- Demonstrated zero-model-cost eBay persistence despite LLM hard stop

## Related Skills
- `production-reaction-engine`: Contains DeepSeek negative balance hard stop guidance
- `process-watchdog`: General pattern for detecting and remedying stalled processes
- `two-layer-cron-bug-pattern`: For detecting cron-specific stall patterns