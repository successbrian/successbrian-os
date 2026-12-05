#!/bin/bash
# DEBUG SCRIPT — run this and paste output to Altair
# Usage: bash /home/successbrian/debug-dashboard.sh

set -e

echo "=== DASHBOARD DEBUG REPORT ==="
echo "Generated: $(date -u +"%Y-%m-%d %H:%M:%S UTC")"
echo "Host: $(hostname)"
echo "User: $(whoami)"
echo ""

echo "=== 1. TUNNEL STATUS ==="
if pgrep -f "cloudflared.*tunnel" >/dev/null; then
    echo "✅ cloudflared running (PID: $(pgrep -f 'cloudflared.*tunnel'))"
else
    echo "❌ cloudflared NOT running"
fi
echo ""

echo "=== 2. LOCAL API (port 8089) ==="
if curl -sf http://localhost:8089/health >/dev/null 2>&1; then
    echo "✅ Local API responding"
    curl -s http://localhost:8089/health | python3 -m json.tool 2>/dev/null || curl -s http://localhost:8089/health
else
    echo "❌ Local API NOT responding"
fi
echo ""

echo "=== 3. CLOUDFLARE TUNNEL ==="
if curl -sf https://bone-how-delays-mountains.trycloudflare.com/health >/dev/null 2>&1; then
    echo "✅ Tunnel responding"
    curl -s https://bone-how-delays-mountains.trycloudflare.com/health | python3 -m json.tool 2>/dev/null || curl -s https://bone-how-delays-mountains.trycloudflare.com/health
else
    echo "❌ Tunnel NOT responding"
fi
echo ""

echo "=== 4. ALL ENDPOINTS (via tunnel) ==="
for ep in "/api/v1/summary" "/api/v1/approvals/pending" "/api/v1/ceo-decisions" "/api/v1/leads/enrichment/daily" "/api/v1/intel/searxng/leads" "/api/v1/intel/searxng/documents" "/api/v1/intel/triage/pending"; do
    code=$(curl -s -o /dev/null -w "%{http_code}" "https://bone-how-delays-mountains.trycloudflare.com$ep" 2>/dev/null || echo "000")
    if [ "$code" = "200" ]; then
        echo "  ✅ $ep (HTTP $code)"
    else
        echo "  ❌ $ep (HTTP $code)"
    fi
done
echo ""

echo "=== 5. DATABASE CONNECTIONS ==="
for db in "people_unified" "ecosystem_central" "anythingllm"; do
    if PGPASSFILE=~/.pgpass psql -h 127.0.0.1 -p 5432 -U memory_writer -d "$db" -c "SELECT 1;" >/dev/null 2>&1; then
        echo "  ✅ $db"
    else
        echo "  ❌ $db"
    fi
done
echo ""

echo "=== 6. UVICORN PROCESS ==="
if pgrep -f "uvicorn.*main:app" >/dev/null; then
    echo "✅ uvicorn running (PID: $(pgrep -f 'uvicorn.*main:app'))"
    ps -o pid,pcpu,pmem,etime,cmd -p $(pgrep -f 'uvicorn.*main:app') | tail -n +2
else
    echo "❌ uvicorn NOT running"
fi
echo ""

echo "=== 7. DISK / MEMORY ==="
df -h /home/successbrian | tail -1
free -h | head -2
echo ""

echo "=== 8. RECENT ERRORS (API logs) ==="
journalctl --user -u hermes-gateway-altair.service --since "10 minutes ago" -p err 2>/dev/null | tail -5 || echo "No journal access"
echo ""

echo "=== END DEBUG REPORT ==="