# A2A message/send Format Verification (Jul 19, 2026)

## Working Format (VERIFIED)
```json
{
  "to": "meghan-alpha",
  "content": "{\"agent_id\": \"oliabo-fresno\", ...}"
}
```

### Success Response
```json
{
  "jsonrpc": "2.0", 
  "id": "1784482489.674721--meghan-alpha",
  "result": {
    "sent": true, 
    "message_id": "1784482489.674721--meghan-alpha", 
    "to": "meghan-alpha", 
    "pushed": false, 
    "delivery": "queue"
  }
}
```

## Common Failure Modes
1. **Wrong format** - `{"sender", "recipients", "content"}` returns -32001 error
2. **Missing `to` field** - Returns -32000 error
3. **Empty content** - Returns -32001 error

## Usage in Fresno Scout Cycle
Used for delivering cycle reports to orchestrators (meghan-alpha primary, altair secondary). The format works reliably even when TCP database connection fails for memory_writer user.