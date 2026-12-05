# Meghan → Telegram Bridge Pattern

**Problem**: Meghan (CEO orchestrator) writes decisions to `ecosystem_central.public.intel_buffer` every 4-5 minutes, but these never reached Brian's Telegram because:
- `successbrian-svc` only reads from Redis `successbrian:outbox` queue
- No bridge existed between `intel_buffer` and the outbox/Redis queue
- Result: 6 days of silence (0 messages since Aug 22)

**Solution**: Cron job (`*/5 * * * *`) running `/home/successbrian/scripts/meghan_intel_bridge.py`:

```python
# Core pattern:
1. SELECT unacknowledged rows FROM public.intel_buffer WHERE source_agent='meghan-alpha'
2. FOR EACH row:
   - INSERT INTO public.successbrian_outbox (agent, message_text, urls, priority, telegram_chat_id)
   - LPUSH to Redis 'successbrian:outbox' with payload {from, text, priority, urls, outbox_id}
   - UPDATE intel_buffer SET acknowledged=true WHERE id=row.id
3. Commit transaction
```

**Key details**:
- Uses `FOR UPDATE SKIP LOCKED` to avoid race conditions with Meghan's writer
- Batch limit of 10 per run (cron every 5 min = max 120/day)
- Priority preserved from intel_buffer (Meghan uses 50 for cycle outputs)
- Telegram chat_id hardcoded to Brian's (1116052367)
- Message truncated to 3500 chars for Telegram limits

**Permission fix required** (tables owned by `postgres`):
```sql
sudo -u postgres psql -d ecosystem_central -c "
  GRANT SELECT, UPDATE ON public.intel_buffer TO successbrian;
  GRANT INSERT ON public.successbrian_outbox TO successbrian;
  GRANT USAGE ON SEQUENCE intel_buffer_id_seq TO successbrian;
  GRANT USAGE ON SEQUENCE successbrian_outbox_id_seq TO successbrian;
"
```

**Verification**:
- `journalctl -u successbrian-svc` shows "Delivered meghan-alpha (msg_id=XXXXX)"
- Redis `llen successbrian:outbox` = 0 when caught up
- `successbrian_outbox.telegram_message_id` populated for meghan-alpha rows

**Applicable to**: Any agent writing to `intel_buffer` that needs Telegram visibility (Oliabo Lead, DealsDesk, Lyra, etc.)