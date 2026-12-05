#!/bin/bash
# Quick model fleet health summary — run from cron or on-demand
echo "=== Model Fleet Health ($(date -u +%Y-%m-%dT%H:%MZ)) ==="
python3 /home/agents/workspace/scripts/model-health-check.py 2>&1 | tail -5
echo ""
echo "=== Degradation Alert (exit 1 if critical) ==="
OK_COUNT=$(python3 -c "import json; d=json.load(open('/home/agents/workspace/config/model-health.json')); print(d['summary']['ok'])")
TOTAL=$(python3 -c "import json; d=json.load(open('/home/agents/workspace/config/model-health.json')); print(d['summary']['total'])")
if [ "$OK_COUNT" -le 2 ]; then
  echo "CRITICAL: $OK_COUNT/$TOTAL models OK — report to Brian"
  exit 1
else
  echo "Fleet OK: $OK_COUNT/$TOTAL"
  exit 0
fi