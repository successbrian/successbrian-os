#!/bin/bash
# Verify auto_huddle.py core functions — API, DB, DeepSeek connectivity
# Usage: bash scripts/verify_auto_huddle.sh
set -e

SCRIPT="/home/successbrian/scripts/auto_huddle.py"
ENV="/home/successbrian/.hermes/.env"

echo "=== Auto-Huddle Verification ==="

# 1. Script exists
[ -f "$SCRIPT" ] && echo "[PASS] auto_huddle.py exists" || { echo "[FAIL] Missing $SCRIPT"; exit 1; }

# 2. .env with API key
grep -q DEEPSEEK_API_KEY "$ENV" && echo "[PASS] DEEPSEEK_API_KEY in .env" || echo "[WARN] API key may be missing"

# 3. Active VPs
VP_COUNT=$(sqlite3 /home/successbrian/ecosystem_central.db "SELECT COUNT(*) FROM huddle_vps WHERE active=1;")
[ "$VP_COUNT" -ge 1 ] && echo "[PASS] $VP_COUNT active VPs" || echo "[WARN] 0 active VPs"

# 4. DeepSeek API
export $(grep -v '^#' "$ENV" | xargs)
RESP=$(python3 -c "
import json, urllib.request, os
key = os.environ.get('DEEPSEEK_API_KEY','')
req = urllib.request.Request('https://api.deepseek.com/v1/chat/completions',
    data=json.dumps({'model':'deepseek-chat','messages':[{'role':'user','content':'Say OK'}],'max_tokens':5}).encode(),
    headers={'Authorization':f'Bearer {key}','Content-Type':'application/json'}, method='POST')
with urllib.request.urlopen(req, timeout=20) as r:
    print(json.loads(r.read())['choices'][0]['message']['content'])
" 2>/dev/null)
[[ "$RESP" =~ OK ]] && echo "[PASS] DeepSeek API responding" || echo "[FAIL] DeepSeek API: $RESP"

# 5. PostgreSQL context
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "SELECT COUNT(*) FROM altair.agent_dreams;" >/dev/null 2>&1 && echo "[PASS] PostgreSQL reachable" || echo "[WARN] PostgreSQL unreachable"

# 6. Redis
redis-cli -a "RedisA2A2026SecurePass" PING 2>/dev/null | grep -q PONG && echo "[PASS] Redis reachable" || echo "[WARN] Redis unreachable"

# 7. Cron entries
CRON_COUNT=$(crontab -l 2>/dev/null | grep -c auto_huddle || true)
[ "$CRON_COUNT" -ge 1 ] && echo "[PASS] $CRON_COUNT cron entries" || echo "[WARN] 0 cron entries"

echo "=== Done ==="
