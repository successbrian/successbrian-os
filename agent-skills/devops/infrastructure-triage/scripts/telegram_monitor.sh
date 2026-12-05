#!/bin/bash
# Telegram session expiry monitor
# Run every 30 minutes to check if stale long-poll sessions have expired
# If ready, alerts Brian so the gateway can be restarted early

TOKEN=*** "TELEGRAM_BOT_TOKEN" /home/successbrian/.hermes/profiles/altair/.env | cut -d'=' -f2 | tr -d '"' | tr -d "'" | xargs)

# Use timeout=0 (no long-poll) for the readiness check
# This does NOT create a new long-poll session
RESPONSE=$(timeout 10 curl -s -w "\nHTTP_CODE:%{http_code}" \
    "https://api.telegram.org/bot${TOKEN}/getUpdates" \
    --data-urlencode "offset=0" \
    --data-urlencode "timeout=0" \
    --connect-timeout 5 --max-time 10 2>/dev/null)

HTTP_CODE=$(echo "$RESPONSE" | tail -1 | cut -d: -f2)

if [ "$HTTP_CODE" = "200" ]; then
    echo "$(date) - TELEGRAM_READY" >> /tmp/telegram_monitor.log
    # Alert Brian via hermes CLI
    hermes --profile altair send "Brian: Telegram stale sessions expired, gateway ready for restart" 2>/dev/null || true
else
    echo "$(date) - TELEGRAM_BUSY (HTTP $HTTP_CODE)" >> /tmp/telegram_monitor.log
fi