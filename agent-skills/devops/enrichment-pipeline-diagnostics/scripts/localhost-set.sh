#!/usr/bin/env bash
"""
Node Zero localhost configuration script.

Ensures that `localhost` resolves to srv1485029 (Node Zero hostname) for
consistent remote connections and PostgreSQL access from Node Zero.

Usage:
  ./localhost-set.sh [dry-run]
    Run without arguments to apply changes, or with 'dry-run' to show what would be changed.
"""

set -euo pipefail

# Current environment
src_ip="100.118.196.66"
src_host="srv1485029"

# Function to print step
info() { echo "[INFO] $*"; }
error() { echo "[ERROR] $*" >&2; }

# Check if running as root (required for /etc/hosts)
if [[ $EUID -ne 0 ]]; then
  error "This script must be run as root. Use sudo."
  exit 1
fi

# Dry-run flag
DRY_RUN=false
if [[ "$1" == "dry-run" ]]; then
  DRY_RUN=true
  info "Running in dry‑run mode (no changes will be made)."
fi

# Update /etc/hosts if needed
add_host() {
  local ip="$1"
  local host="$2"
  if ! grep -q "^${ip}[[:space:]]\+${host}[[:space:]]*$" /etc/hosts; then
    if $DRY_RUN; then
      info "Would add: ${ip} ${host}"
    else
      echo "${ip} ${host}" >> /etc/hosts
      info "Added: ${ip} ${host}"
    fi
  else
    info "Already present: ${ip} ${host}"
  fi
}

# Ensure srv1485029 maps to Node Zero IP
add_host "${src_ip}" "${src_host}"

# Ensure localhost points to the same IP (prefer IP over 127.0.0.1 for Node Zero)
if grep -q "^127\.0\.0\.1[[:space:]]*localhost$" /etc/hosts; then
  # Check if we also have an entry for localhost pointing to our node IP
  if ! grep -q "^${src_ip}[[:space:]]\+localhost[[:space:]]*$" /etc/hosts; then
    if $DRY_RUN; then
      info "Would replace 127.0.0.1 localhost with ${src_ip} localhost (use with caution)."
    else
      sed -i "s/^127\.0\.0\.1[[:space:]]*localhost$/${src_ip} localhost/" /etc/hosts
      info "Replaced 127.0.0.1 localhost with ${src_ip} localhost."
    fi
  fi
else
  # Already configured differently, just add srv1485029 if missing
  info "localhost entry already configured differently."
fi

# Show current mappings
info "Current /etc/hosts mappings for ${src_host} and localhost:"
grep -E "^${src_ip}[[:space:]]+(${src_host}|localhost)" /etc/hosts || true

info "Script complete. Note: altering /etc/hosts can affect DNS resolution on this host."