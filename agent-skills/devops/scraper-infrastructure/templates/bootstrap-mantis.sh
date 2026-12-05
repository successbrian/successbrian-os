#!/bin/bash
#
# Bootstrap script for mantis scraping nodes (foxtrot5/6/7/8)
# Run this after Ubuntu install completes
#

set -e

echo "=== Mantis Node Bootstrap ==="
echo "Starting: $(date)"

# 1. Install system dependencies
echo "Installing system packages..."
apt-get update
apt-get install -y python3-pip python3-venv curl wget openssh-server

# 2. Create mantis user if not exists
id mantis &>/dev/null || useradd -m -s /bin/bash mantis

# 3. Setup workspace
echo "Setting up /opt/mantis..."
mkdir -p /opt/mantis/{data,config,images,scripts,logs}
chown -R mantis:mantis /opt/mantis

# 4. Create Python venv
echo "Creating Python environment..."
su - mantis -c 'python3 -m venv /opt/mantis/venv' || {
    echo "ERROR: venv failed, install python3-venv first"
    exit 1
}

# 5. Install Python dependencies
su - mantis -c 'source /opt/mantis/venv/bin/activate && pip install --upgrade pip'
su - mantis -c 'source /opt/mantis/venv/bin/activate && pip install psycopg2-binary playwright httpx'
su - mantis -c 'source /opt/mantis/venv/bin/activate && playwright install chromium --with-deps'

# 6. Install systemd service template
cat > /etc/systemd/system/mantis-pull.service << 'EOF'
[Unit]
Description=Mantis Workload Pull (hourly)
After=network.target

[Service]
Type=oneshot
User=mantis
WorkingDirectory=/opt/mantis
EnvironmentFile=/opt/mantis/config/database.env
ExecStart=/opt/mantis/venv/bin/python /opt/mantis/pull-workload.py

[Install]
WantedBy=multi-user.target
EOF

# Hourly cron
echo "0 * * * * mantis /opt/mantis/venv/bin/python /opt/mantis/pull-workload.py" > /etc/cron.d/mantis-pull
chmod 644 /etc/cron.d/mantis-pull

# 7. Verify installation
echo "Verifying setup..."
su - mantis -c 'source /opt/mantis/venv/bin/activate && python3 -c "import playwright; import psycopg2; print(\"Deps OK\")"' || {
    echo "ERROR: Dependencies failed"
    exit 1
}

echo "=== Bootstrap Complete ==="
echo "Next steps:"
echo "1. Join Tailscale: tailscale up"
echo "2. Set DB password: edit /opt/mantis/config/database.env"
echo "3. Test pull: /opt/mantis/venv/bin/python /opt/mantis/pull-workload.py"