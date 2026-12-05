# Pipeline Status Report Template

Use when sending status updates to oliabo-edina and meghan-alpha via A2A.

## Status Message Format

```
SearXNG Pipeline Status Report — {timestamp}

{agent_name} @ {host} | Step {training_step}/{max_step} ({epoch_pct}%)

[BRIDGE DAEMON]
  Unprocessed: {unprocessed_count}
  Now processing: {processing_rate}/cycle (was 0/cycle)

[OLD PATH] searxng_raw
  Pending: {old_pending}
  Routed to 36: {routed_36}

[TRAINING]
  Progress: {step}/{max} steps
  Epoch: {epoch}
  Loss: {loss}

[INTEGRATION]
  {integration_status}
```

## A2A Message Examples

### Pipeline Health Report
```python
msg = f"""SearXNG Pipeline Status — {int(time.time())}

Bridge daemon processing {unprocessed} unprocessed results.
Old path: {old_pending} pending in searxng_raw, {routed_36} routed to Qwen 3.6.
Training at step {step}/{max} ({epoch:.1%} epoch).
Bridge starvation fix applied: snippet > 30 chars now accepted."""

send_a2a_message("oliabo-edina", msg, msg_type="status")
```

### Training Progress Update
```python
msg = f"Brain Training Progress: step {step}/{max} complete ({epoch:.1%}). Bridge daemon processed {processed} new results. Ready for next batch."
send_a2a_message("brian", msg, msg_type="progress")
```

### Directive Request
```python
msg = f"REQUEST: Need fresh queries for searxng_search_queue — old path has {old_pending} pending waiting extraction. Provide 50-100 new queries?"
send_a2a_message("meghan-alpha", msg, msg_type="directive")
```