#!/bin/bash
# Instagram Block Recovery - Kill retry loop and verify block status
# Run this when IG returns 429/403 for 10+ consecutive cycles

# 1. Kill all IG daemon processes (stops retry loop that resets cooldown)
pkill -9 -f ig_daemon
echo "Killed IG daemon processes"

# 2. Check if profile is still blocked
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "https://www.instagram.com/sipology/" --max-time 10)
echo "Instagram profile status: $STATUS"

if [ "$STATUS" = "200" ]; then
    echo "Cooldown may have cleared - try one instagrapi login"
    # One careful login attempt only
elif [ "$STATUS" = "403" ]; then
    echo "Still blocked - wait 24-72 hours before retrying"
else
    echo "Unexpected status $STATUS - investigate"
fi

# 3. Update heartbeat state
cat > /home/successbrian/memory/heartbeat-state.json << EOF
{
  "lastChecks": {
    "instagram_scraper": $(date +%s)
  },
  "issues": {
    "instagram_scraper_blocked": $([ "$STATUS" = "403" ] && echo "true" || echo "false")
  }
}
EOF