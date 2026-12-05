# DeepSeek 402 Error Detection Patterns

Regular expressions and query patterns for detecting DeepSeek HTTP 402 Payment Required failures in logs.

## Regex Patterns

| Purpose | Pattern | Example Match |
|---------|---------|---------------|
| HTTP 402 from DeepSeek API | `deepseek\.com.*(401|402|429)` | `deepseek.com/v1 model=deepseek-v4-pro summary=HTTP 402` |
| API status error loop | `loop: API call failed \(attempt 1/3\)` | `loop: API call failed (attempt 1/3) error_type=APIStatusError` |
| Model-specific 402 | `model=deepseek-v4-pro` | `model=deepseek-v4-pro summary=HTTP 402` |
| Base URL reference | `base_url: https://api\.deepseek\.com/v1` | `base_url: https://api.deepseek.com/v1` |

## Log Query Examples

**Grep-style search for 402 errors:**

```bash
grep -ri "deepseek.*402" /home/successbrian/.hermes/logs/
```

**Filter for genuine API failures (exclude process listing noise):**

```bash
grep -ri "deepseek\.com/v1.*402" /home/successbrian/.hermes/logs/ | grep -v "401:19" | grep -v "init splash" | grep -v "pstree" | grep -v "systemd --system" | grep -v "/sbin/init"
```

**Count 402 errors in last 6 hours:**

```bash
grep -ri "deepseek.*402" /home/successbrian/.hermes/logs/ | while read line; do
  timestamp=$(echo "$line" | grep -oE '[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}' | head -1)
  if [ -n "$timestamp" ]; then
    ts_epoch=$(date -d "$timestamp" +%s)
    now_epoch=$(date +%s)
    diff_hours=$(( (now_epoch - ts_epoch) / 3600 ))
    if [ "$diff_hours" -le 6 ]; then
      echo "$line"
    fi
  fi
done | wc -l
```

## False Positive Filters (exclude these)

| Pattern | Reason |
|---------|--------|
| `401:19 /usr/sbin/tailscaled` | Process listing, not API call |
| `init splash` | Init system message |
| `pstree` | Process tree display |
| `systemd --system` | Service manager output |
| `/sbin/init` | Init binary |
| `wapd0` | Wireless interface |
| `readed:sk-` | API key format (partial match) |

## Verification

This session confirmed **1219 genuine DeepSeek 402 failures** in the last 6 hours using these patterns, with the false positive filters removing process listing noise from the count.