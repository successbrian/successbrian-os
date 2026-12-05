#!/bin/bash
# Bridge NAT Setup - WiFi-to-Ethernet sharing
# Run on foxtrot5 after WiFi connects

ETH_IFACE=$(ip link show | grep -E "^[0-9]+:" | grep -iE "eth|enp" | head -1 | sed 's/://g' | awk '{print $2}')
WIFI_IFACE=$(ip link show | grep -E "^[0-9]+:" | grep -iE "wl|wlan" | head -1 | sed 's/://g' | awk '{print $2}')

if [ -z "$WIFI_IFACE" ] || [ -z "$ETH_IFACE" ]; then
    echo "Error: Could not detect WiFi/eth interfaces"
    echo "Available: $(ip link show | grep -E "^[0-9]+:" | awk '{print $2}' | tr -d ':')"
    exit 1
fi

echo "Setting up NAT: WiFi=$WIFI_IFACE (WAN) -> ETH=$ETH_IFACE (LAN)"

# Create bridge if not exists
if ! ip link show br0 >/dev/null 2>&1; then
    echo "Creating bridge br0..."
    ip link add name br0 type bridge
    ip link set br0 up
    ip link set $ETH_IFACE up
    ip link set $ETH_IFACE master br0
fi

# Get WiFi IP for NAT
WIFI_IP=$(ip -4 -br addr show $WIFI_IFACE | awk '{print $3}' | cut -d'/' -f1)

if [ -z "$WIFI_IP" ]; then
    echo "Error: WiFi interface not configured with IP"
    echo "Connect to WiFi first, then run this script"
    exit 1
fi

# Clear old rules
iptables -t nat -F
iptables -F

# NAT for outbound traffic from eth side
iptables -t nat -A POSTROUTING -o $WIFI_IFACE -j MASQUERADE

# Allow forwarding
iptables -A FORWARD -i $ETH_IFACE -o $WIFI_IFACE -j ACCEPT
iptables -A FORWARD -i $WIFI_IFACE -o $ETH_IFACE -m state --related,established -j ACCEPT

echo "Bridge NAT configured successfully"
echo "Eth clients can use static IP: 192.168.100.x/24 gw=$WIFI_IP"