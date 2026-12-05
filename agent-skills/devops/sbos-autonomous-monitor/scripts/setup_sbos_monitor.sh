#!/usr/bin/env bash
# SBOS Monitor - Quick Start Script

set -e

echo "=== SBOS Autonomous Monitor Setup ==="

# Copy service file
echo "Installing systemd service..."
sudo cp /home/successbrian/sbos-monitor.service /etc/systemd/system/sbos-monitor.service

# Reload systemd
echo "Reloading systemd..."
sudo systemctl daemon-reload

# Enable and start
echo "Enabling and starting sbos-monitor..."
sudo systemctl enable sbos-monitor
sudo systemctl start sbos-monitor

# Check status
sleep 2
sudo systemctl status sbos-monitor

echo ""
echo "=== SBOS Monitor Started ==="
echo "Check logs: sudo journalctl -u sbos-monitor -f"
echo "Check status: sudo systemctl status sbos-monitor"
echo "Run once manually: python3 /home/successbrian/sbos_monitor.py --once"