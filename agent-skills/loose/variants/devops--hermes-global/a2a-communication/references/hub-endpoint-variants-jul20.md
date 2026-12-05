## Hub Endpoint Variants (Verified Jul 20, 2026)

Both endpoints work identically for JSON-RPC v3.0.0 on Node Zero (100.118.196.66):

| Endpoint | Path | Verified | Notes |
|----------|------|----------|-------|
| Root | `http://100.118.196.66:18087` | ✅ | Standard endpoint used in most examples |
| Versioned | `http://100.118.196.66:18087/jsonrpc` | ✅ | Used by Atlanta scout, Fresno verified Jul 20 |

### Recommendation
Use `/jsonrpc` suffix for explicit versioning. Both paths are accepted by hub v3.0.0.

### Example
```python
HUB = "http://100.118.196.66:18087/jsonrpc"  # Explicit version
```