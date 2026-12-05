# Fleet Wake Protocol (Sep 18, 2026)

When waking a cron session with no user present, follow this triage order:

## Phase 1: Fleet Status (5 min)
1. Check all agent processes: `ps aux | grep -E "altair|dealsdesk|oliabo|vera|meghan|n8n" | grep -v grep`
2. Check systemd: `systemctl is-active <service>` for each gateway service
3. Note which are ALIVE, DEAD, or MASKED
4. Check A2A alert: `cat ~/.a2a-alert` and `cat ~/A2A-INBOX.md` (then clear both)

## Phase 2: Wake Actions (10 min)
5. RESTART agents that are DEAD and can be restarted: `systemctl restart <service>`
6. If systemctl fails ("Interactive authentication required"), escalate to Brian
7. Note which processes CANNOT be restarted from cron context

## Phase 3: Data Verification (10 min)
8. DB-FIRST: Before querying any table, run \dt or query information_schema.tables to verify the table exists in the target database
9. Check pipeline status: query revenue streams, pipeline health, monitoring staleness
10. Query knowledge_bridge for recent agent broadcasts (last 6h)
11. Query agent_dreams for recent session reports

## Phase 4: Action Items (10 min)
12. Create action_items for issues requiring Brian's decision
13. Write dream to agent_dreams
14. Broadcast findings to knowledge_bridge (target='all')
15. Write second_brain entry for session state

## Key Learnings (Sep 18)
- systemctl restart fails from cron - only is-active/is-enabled checks work
- Tables can be in unexpected databases: content_queue in altair (not public), opportunity_mine in public (not ecosystem)
- meghan-alpha restarted successfully even though process was DEAD
- pgbouncer is MASKED (not just inactive) - needs foreground intervention
- Always write dream + broadcast even in cron mode - persistence matters
