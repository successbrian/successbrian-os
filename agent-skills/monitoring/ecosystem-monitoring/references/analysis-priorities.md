# :30 Analysis Output Format

Standard priority levels for ecosystem analysis messages pushed to Redis:

- **priority=1**: Issues requiring Brian's attention
- **priority=2**: Status updates (system health signals, not raw data)
- **priority=3**: Questions (ONE at a time, so Brian can reply individually)

Each message format:
```json
{"from":"altair","text":"signal","priority":2,"urls":[]}
```

Questions must be answerable with a single reply. Push each question separately via individual lpush calls.
