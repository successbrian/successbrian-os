# A2A Hub Diagnostic Pattern — June 2026

## When Hub Unreachable

Connection to `http://100.118.196.66:18087` fails with timeout/exit -1.

### Immediate Diagnostic Steps

1. **Test basic connectivity:**
   ```bash
   curl -s -X POST http://100.118.196.66:18087 -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"rpc.discover","id":1}'
   ```

2. **Check if services run independently of A2A:**
   ```bash
   systemctl status searxng-worker.service
   ps aux | grep searxng_worker | grep -v grep
   ```

3. **Fall back to database checks:**
   ```bash
   # Check pipeline tables directly
   psql ecosystem_central -c "SELECT COUNT(*) FROM pipeline.searxng_results WHERE processed=false;"
   psql people_unified -c "SELECT COUNT(*) FROM people.tasks WHERE task_type='qwen2.5_task' AND status='pending';"
   ```

### Key Insight

The SearXNG worker (`searxng-worker.service`) is a **standalone systemd service** independent of the A2A hub. When hub is down:
- A2A messaging fails
- Pipeline workers continue operating
- Check database state directly instead of relying on A2A reports

### Recovery Pattern

When hub comes back online:
1. Verify hub with `rpc.discover`
2. Check for queued A2A messages that may have accumulated
3. Resume normal monitoring flow