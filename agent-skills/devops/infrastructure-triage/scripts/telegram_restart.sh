#!/bin/bash
# Telegram session expiry wait + gateway restart script
# Run at scheduled time (e.g., 6am) after Telegram long-poll sessions have expired

TOKEN=$(grep "TELEGRAM_BOT_TOKEN" /home/successbrian/.hermes/profiles/altair/.env | cut -d'=' -f2 | tr -d '"' | tr -d "'" | xargs)

echo "$(date) - Checking Telegram readiness..."

# Use timeout=0 (no long-poll) to check if Telegram is ready
# DO NOT use timeout=1 or any long-poll value — it creates a new session that blocks the gateway
RESPONSE=$(timeout 10 curl -s -w "\nHTTP_CODE:%{http_code}" \
    "https://api.telegram.org/bot${TOKEN}/getUpdates" \
    --data-urlencode "offset=0" \
    --data-urlencode "timeout=0" \
    --connect-timeout 5 --max-time 10 2>/dev/null)

HTTP_CODE=$(echo "$RESPONSE" | tail -1 | cut -d: -f2)

if [ "$HTTP_CODE" = "200" ]; then
    echo "$(date) - Telegram READY, starting gateway..."
    sudo systemctl start hermes-gateway-altair.service
    sleep 10
    # Check if gateway connected successfully
    if grep -q "telegram connected\|Telegram connected\|Connected to Telegram" /home/successbrian/.hermes/profiles/altair/logs/gateway.log 2>/dev/null; then
        echo "$(date) - Gateway started successfully, Telegram connected!"
    else
        echo "$(date) - Gateway started but Telegram connection status unclear, checking logs..."
        tail -5 /home/successbrian/.hermes/profiles/altair/logs/gateway.log
    fi
else
    echo "$(date) - Telegram NOT READY (HTTP $HTTP_CODE), gateway NOT started"
    exit 1
fi