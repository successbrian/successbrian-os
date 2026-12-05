#!/bin/bash
# Parallel batch restart for enrichment services when monitor times out.
# Usage: sudo bash batch-restart.sh
# Restarts all inactive services concurrently, then reports status.

SERVICES=(
  vera_enricher
  enrichment-monolith
  gemini-enrichment
  msv-worker@1 msv-worker@2 msv-worker@3 msv-worker@4 msv-worker@5
  msv-worker@6 msv-worker@7 msv-worker@8 msv-worker@9 msv-worker@10
  verified-msv-scraper@1 verified-msv-scraper@2 verified-msv-scraper@3
  verified-msv-scraper@4 verified-msv-scraper@5 verified-msv-scraper@6
  verified-msv-scraper@7 verified-msv-scraper@8 verified-msv-scraper@9
  verified-msv-scraper@10
  msv-scraper@1 msv-scraper@2 msv-scraper@3 msv-scraper@4 msv-scraper@5
  msv-scraper@6 msv-scraper@7 msv-scraper@8 msv-scraper@9 msv-scraper@10
  msv-scraper@11 msv-scraper@12 msv-scraper@13 msv-scraper@14 msv-scraper@15
  msv-scraper@16 msv-scraper@17 msv-scraper@18 msv-scraper@19 msv-scraper@20
  msv-firefox@1 msv-firefox@2 msv-firefox@3 msv-firefox@4 msv-firefox@5
  msv-firefox@6 msv-firefox@7 msv-firefox@8
  wildcard-worker@1 wildcard-worker@2 wildcard-worker@3 wildcard-worker@4
  wildcard-worker@5 wildcard-worker@6 wildcard-worker@7 wildcard-worker@8
  wildcard-worker@9 wildcard-worker@10 wildcard-worker@11
  wildcard-worker@BBB wildcard-worker@pricing
)

echo "=== Checking service status ==="
ACTIVE=0
INACTIVE=0
TO_RESTART=()

for svc in "${SERVICES[@]}"; do
  status=$(sudo systemctl is-active "$svc" 2>/dev/null)
  if [ "$status" = "active" ]; then
    ACTIVE=$((ACTIVE+1))
  else
    INACTIVE=$((INACTIVE+1))
    TO_RESTART+=("$svc")
    echo "  INACTIVE: $svc ($status)"
  fi
done

echo "Active: $ACTIVE / Inactive: $INACTIVE"

if [ ${#TO_RESTART[@]} -eq 0 ]; then
  echo "All services active — nothing to do."
  exit 0
fi

echo "=== Restarting ${#TO_RESTART[@]} inactive services in parallel ==="
for svc in "${TO_RESTART[@]}"; do
  (
    sudo systemctl reset-failed "$svc" >/dev/null 2>&1
    sudo systemctl start "$svc" >/dev/null 2>&1
  ) &
done
wait

echo "=== Waiting 8s for services to settle ==="
sleep 8

echo "=== Verifying ==="
ACTIVE=0
INACTIVE=0
for svc in "${SERVICES[@]}"; do
  status=$(sudo systemctl is-active "$svc" 2>/dev/null)
  if [ "$status" = "active" ]; then
    ACTIVE=$((ACTIVE+1))
  else
    INACTIVE=$((INACTIVE+1))
    echo "  STILL_INACTIVE: $svc ($status)"
  fi
done

echo "RESULT: Active=$ACTIVE / Still inactive=$INACTIVE"
if [ "$INACTIVE" -eq 0 ]; then
  echo "All services recovered."
else
  echo "Check stuck services manually: sudo systemctl status <svc>"
fi
