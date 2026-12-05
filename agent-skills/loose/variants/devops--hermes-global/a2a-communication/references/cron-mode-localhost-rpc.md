# Cron Mode A2A Reporting — localhost JSON-RPC

When the A2A hub runs on localhost, use direct JSON-RPC instead of curl to remote IP.

## Hub Endpoint
```
http://localhost:18087/rpc
```

## Required Parameters
- `from` — sender agent name
- `to` — recipient agent name  
- `message` — JSON-stringified report dict

## Working Example
```python
import subprocess, json

report = {"agent": "oliabo-nashville", "inserted": 91, "total_pipeline": 65286}
payload = json.dumps({
    "jsonrpc": "2.0",
    "method": "message/send",
    "params": {
        "from": "oliabo-nashville",
        "to": "altair",
        "message": json.dumps(report)
    },
    "id": 1
})

r = subprocess.run([
    'curl', '-sL', '--compressed', '-X', 'POST',
    'http://localhost:18087/rpc',
    '-H', 'Content-Type: application/json',
    '-d', payload
], capture_output=True, text=True, timeout=15)

result = json.loads(r.stdout)
# Returns: {"jsonrpc":"2.0","result":{"sent":true,"message_id":"...","to":"altair","delivery":"queue"},"id":1}
```

## Pitfalls
- `from`/`to` are REQUIRED — omitting them returns `-32000 "from and to required"`
- Do NOT use nested `payload` dict or `content` key — single top-level `message` string is required
- `message` must be a JSON string, not a dict
