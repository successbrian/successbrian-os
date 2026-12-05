#!/bin/bash
# Deployment verification script for Altair Dashboard
# Usage: ./scripts/verify-deploy.sh [api_base_url] [pwa_url]

set -e

API_BASE="${1:-http://localhost:8089}"
PWA_URL="${2:-https://marine-willow-2x63.here.now}"

echo "=== Dashboard Deployment Verification ==="
echo "API Base: $API_BASE"
echo "PWA URL: $PWA_URL"
echo ""

# 1. Health check
echo "1. Health check..."
curl -sf "$API_BASE/health" | python3 -m json.tool
echo ""

# 2. Summary endpoint
echo "2. Summary endpoint..."
curl -sf "$API_BASE/api/v1/summary" | python3 -m json.tool
echo ""

# 3. MSV enrichment 7-day
echo "3. MSV enrichment (7 days)..."
curl -sf "$API_BASE/api/v1/leads/enrichment/msv-daily?days=7" | python3 -m json.tool
echo ""

# 4. MSV today count
echo "4. MSV today count..."
curl -sf "$API_BASE/api/v1/leads/enrichment/msv/today/count" | python3 -m json.tool
echo ""

# 5. Enrichment 30-day
echo "5. Enrichment (30 days)..."
curl -sf "$API_BASE/api/v1/leads/enrichment/daily?days=30" | python3 -m json.tool | head -20
echo ""

# 6. CEO decisions
echo "6. CEO decisions..."
curl -sf "$API_BASE/api/v1/ceo-decisions?limit=5" | python3 -m json.tool
echo ""

# 7. Intel feed
echo "7. Intel feed..."
curl -sf "$API_BASE/api/v1/intel/searxng/documents?limit=5" | python3 -m json.tool
echo ""

# 8. Leads
echo "8. SearXNG leads..."
curl -sf "$API_BASE/api/v1/intel/searxng/leads?limit=5" | python3 -m json.tool
echo ""

# 9. PWA loads
echo "9. PWA HTML loads..."
curl -sf "$PWA_URL/" | head -5
echo ""

# 10. CORS check
echo "10. CORS headers..."
curl -s -I -X OPTIONS "$API_BASE/api/v1/summary" -H "Origin: $PWA_URL" -H "Access-Control-Request-Method: GET" 2>&1 | grep -i "access-control"
echo ""

echo "=== All checks complete ==="