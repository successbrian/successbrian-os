# Free Model Validation Pattern

Query Kilo Code gateway for available free models at huddle startup.

## API Call

```python
import urllib.request, json

key = os.environ.get("KILOCODE_API_KEY", "")
req = urllib.request.Request(
    "https://api.kilo.ai/api/gateway/models",
    headers={"Authorization": f"Bearer {key}"}
)
with urllib.request.urlopen(req, timeout=10) as resp:
    data = json.loads(resp.read())
models = data.get('data', data) if isinstance(data, dict) else data

free = set()
for m in models[:100]:
    mid = m.get('id', m.get('name', ''))
    if ':free' in mid or 'free' in str(m.get('pricing','')).lower():
        free.add(mid)
```

## Current Free Models (Aug 5, 2026)

- `kilo-auto/free` — auto-routing to best free model
- `stepfun/step-3.7-flash:free`
- `inclusionai/ling-3.0-flash:free`
- `poolside/laguna-s-2.1:free` — replacement for removed laguna m.1
- `tencent/hy3:free`
- `deepseek/deepseek-v4-pro:discounted`

## Removed / Unavailable

- `poolside/laguna-m.1:free` — REMOVED. VPs using this need migration.
- Gemini 2.0 flash — still listed but has bandwidth restrictions; prefer DeepSeek.

## VP Model Recommendations

| Current Model | Status | Recommendation |
|--------------|--------|----------------|
| laguna m.1 | ❌ Removed | laguna-s-2.1:free or kilo-auto/free |
| gemini 2.0 flash | ⚠️ Bandwidth | deepseek v4 pro |
| nemotron 120b | ⚠️ Slow | OK for deliberation, set 300s timeout |
| deepseek v4 pro | ✅ | Best option overall |
| ling 3.0 flash | ✅ | Good for enrichment |
