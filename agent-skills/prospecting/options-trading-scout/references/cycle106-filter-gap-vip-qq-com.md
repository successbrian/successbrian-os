# Cycle 106 — Filter Gap: `vip.qq.com`

## Issue

`Zhisheng Huang <sam2015@vip.qq.com>` slipped through `drain_netnew_reserves.py`
email validation. `vip.qq.com` is a Chinese QQ email variant NOT present in
`BLOCKED_DOMAINS` (only `qq.com` was blocked).

## Fix

Added to `BLOCKED_DOMAINS` set in `scripts/drain_netnew_reserves.py`:

```python
# Chinese free email providers (cycle 105: foxmail.com; cycle 106: vip.qq.com)
"qq.com","163.com","189.cn","foxmail.com","sina.com","88.com","qq.fr","126.com","56qq.com",
"vip.qq.com","qq.pmail.cn",
```

`vip.qq.com` and `qq.pmail.cn` are both Tencent QQ mail subdomains used as
free email providers by non-trader individuals. They should be blocked
alongside `qq.com`, `foxmail.com`, etc.

## Impact

Cycle 106 inserted `sam2015@vip.qq.com` as person #277829378 (Zhisheng Huang).
This is a false positive — a nautilus_trader contributor whose email domain
indicates a Chinese free email account, not a professional trader.

**Recommendation:** Add a cleanup query to flag/remove this row, or at minimum
flag it for manual review by the enrichment pipeline.
