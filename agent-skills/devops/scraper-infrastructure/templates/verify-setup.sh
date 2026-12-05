#!/bin/bash
# Verify foxtrot5/mantis setup after USB bootstrap
# Run after setup-all.sh completes

set -e

echo "=== Foxtrot5 Setup Verification ==="

# Check Python and venv
echo "Checking Python..."
python3 --version || echo "FAIL: Python not found"
[ -d "/opt/mantis/venv" ] && echo "OK: venv exists" || echo "FAIL: venv missing"

# Check DB connectivity
echo "Checking DB connection..."
if [ -f "/opt/mantis/config/database.env" ]; then
    source /opt/mantis/config/database.env
    PGPASSWORD="$DB_PASSWORD" psql -h 100.118.53.47 -U "$DB_USER" -d "$DB_NAME" -c "SELECT 1;" 2>/dev/null && echo "OK: DB reachable" || echo "FAIL: DB connection"
else
    echo "WARN: database.env not found at /opt/mantis/config/database.env"
fi

# Check Playwright
echo "Checking Playwright..."
/opt/mantis/venv/bin/python -c "import playwright; print(f'OK: Playwright {playwright.__version__}')" 2>/dev/null || echo "FAIL: Playwright not installed"

# Check scrapers
echo "Checking scrapers..."
systemctl is-active mantis-msv@1 2>/dev/null && echo "OK: Scraper 1 running" || echo "WARN: Scraper 1 not active"

# Check model
echo "Checking Qwen model..."
[ -d "/opt/models/qwen-2.5-7b" ] && echo "OK: Model dir exists" || echo "WARN: Model dir missing (run setup-qwen2.5-7b.sh)"

echo "=== Verification Complete ==="