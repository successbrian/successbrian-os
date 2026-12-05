#!/bin/bash
# Audit That's Them scraper status across Alpha and Zero nodes

echo "=== That's Them Scraper Status ==="
echo "Checked: $(date '+%Y-%m-%d %H:%M:%S')"
echo

# Alpha check
echo "--- Alpha (k11-alpha) ---"
if pgrep -f "thatsthem_slow_scraper.py" > /dev/null 2>&1; then
    PID=$(pgrep -f "thatsthem_slow_scraper.py" | head -1)
    UPTIME=$(ps -p $PID -o etime --no-headers 2>/dev/null | tr -d ' ')
    LOG_LINES=$(wc -l < /home/successbrian/thatsthem_alpha.log 2>/dev/null || echo "0")
    echo "  Status: RUNNING (PID: $PID, uptime: $UPTIME)"
    echo "  Log size: $LOG_LINES lines"
    if [ "$LOG_LINES" -gt 0 ]; then
        RATE=$(tail -5 /home/successbrian/thatsthem_alpha.log 2>/dev/null | grep -c "RATE LIMITED" || echo "0")
        if [ "$RATE" -gt 0 ]; then
            echo "  ⚠️  Rate limited ($RATE consecutive blocks detected)"
        fi
    fi
else
    echo "  Status: NOT RUNNING"
fi

# Zero check
echo
echo "--- Zero (srv1485029 / 100.118.196.66) ---"
ZT1=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no root@100.118.196.66 "tail -2 /root/thatsthem_zt1.log 2>/dev/null | grep -c 'scraper' || echo 0" 2>/dev/null)
ZT2=$(ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no root@100.118.196.66 "tail -2 /root/thatsthem_zt2.log 2>/dev/null | grep -c 'scraper' || echo 0" 2>/dev/null)

if [ "$ZT1" -gt 0 ] || [ "$ZT2" -gt 0 ]; then
    echo "  Status: ACTIVE scrapers"
    ssh -o ConnectTimeout=5 -o StrictHostKeyChecking=no root@100.118.196.66 "tail -1 /root/thatsthem_zt1.log 2>/dev/null; tail -1 /root/thatsthem_zt2.log 2>/dev/null" 2>/dev/null || echo "  (ssh log fetch failed)"
else
    echo "  Status: No scraper activity detected"
fi

echo
echo "--- Pending Leads (tracey_biller, MSV not run) ---"
psql -h /var/run/postgresql -U successbrian -d people_unified -t -c "SELECT COUNT(*) FROM people.people p WHERE p.source IN ('tracey_biller:hawaii', 'tracey_biller:hot_list', 'tracey_biller:nutrition_networkers') AND p.primary_email IS NULL AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id) AND p.msv_date IS NULL" 2>/dev/null | xargs echo "  Count:"

echo
echo "================================="