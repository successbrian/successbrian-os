# A2A Hub HTTP 500 Error Pattern

## Symptom
`send_a2a_message("meghan-alpha", ...)` returns `{'error': 'HTTP Error 500: Internal Server Error'}`

## Diagnosis Commands
```bash
# Check hub health directly
curl -s -X POST http://100.118.196.66:18087 -d '{"jsonrpc":"2.0","method":"rpc.discover","id":1}'

# Check if Node Zero needs restart
ssh zero 'systemctl status node-zero-a2a'

# Check for stuck messages in hub logs
ssh zero 'tail -20 /var/log/node-zero-a2a.log'
```

## Fallback Strategy
When hub errors (500 or unreachable):

1. **Don't fail the cron job** - catch exceptions and continue
2. **Write status to file** for downstream retrieval:
   ```python
   import json
   with open('/home/successbrian/searxng-pipeline/collab_status.json', 'w') as f:
       json.dump({"timestamp": time.time(), "status": "hub_error"}, f)
   ```
3. **Log the error** to monitor log for debugging
4. **Next successful heartbeat** can transmit buffered status

## Recovery
- HTTP 500 errors often resolve on next hub restart
- Check if recipient agent has inbox overflow (meghan-alpha was stale)
- Agent may be offline → hub rejects or delays message delivery