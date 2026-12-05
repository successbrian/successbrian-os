#!/bin/bash
# Template script to update a service to use PgBouncer instead of direct PostgreSQL connection
# Usage: ./pgbouncer-service-update.sh <service-name> [--env-file <path>]

SERVICE_NAME="$1"
ENV_FILE="${2:-/vibecoder/.env}"

if [ -z "$SERVICE_NAME" ]; then
  echo "Usage: $0 <service-name> [--env-file <path>]"
  exit 1
fi

# Update the service environment to use PgBouncer
echo "Updating $SERVICE_NAME to use PgBouncer on port 6432..."

# Create backup of current service file
SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"
if [ -f "$SERVICE_FILE" ]; then
  cp "$SERVICE_FILE" "${SERVICE_FILE}.bak.$(date +%Y%m%d_%H%M%S)"
  echo "Backed up $SERVICE_FILE"
else
  # Try with @ for template services
  SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}@.service"
  if [ -f "$SERVICE_FILE" ]; then
    cp "$SERVICE_FILE" "${SERVICE_FILE}.bak.$(date +%Y%m%d_%H%M%S)"
    echo "Backed up $SERVICE_FILE"
  else
    echo "Error: Service file not found for $SERVICE_NAME"
    exit 1
  fi
fi

# Update EnvironmentFile if it exists, or add it
if grep -q "^EnvironmentFile=" "$SERVICE_FILE"; then
  sed -i "s|^EnvironmentFile=.*|EnvironmentFile=$ENV_FILE|" "$SERVICE_FILE"
else
  # Insert EnvironmentFile after [Service] section
  sed -i "/^\[Service\]/a EnvironmentFile=$ENV_FILE" "$SERVICE_FILE"
fi

# Add/update Environment variables in the env file
if [ -f "$ENV_FILE" ]; then
  cp "$ENV_FILE" "${ENV_FILE}.bak.$(date +%Y%m%d_%H%M%S)"
else
  touch "$ENV_FILE"
fi

# Ensure required variables are set
grep -q "^PGHOST=" "$ENV_FILE" || echo "PGHOST=127.0.0.1" >> "$ENV_FILE"
grep -q "^PGPORT=" "$ENV_FILE" || echo "PGPORT=6432" >> "$ENV_FILE"
grep -q "^PGDATABASE=" "$ENV_FILE" || echo "PGDATABASE=people_unified" >> "$ENV_FILE"
grep -q "^PGUSER=" "$ENV_FILE" || echo "PGUSER=memory_writer" >> "$ENV_FILE"
grep -q "^PGPASSWORD=" "$ENV_FILE" || echo "PGPASSWORD=" >> "$ENV_FILE"

# Reload systemd and restart service
echo "Reloading systemd daemon..."
sudo systemctl daemon-reload

echo "Restarting $SERVICE_NAME..."
sudo systemctl restart "$SERVICE_NAME"

# Wait a moment then check status
sleep 3
echo "Status of $SERVICE_NAME:"
sudo systemctl status "$SERVICE_NAME" --no-pager -l | head -10

# Test PgBouncer connection if we can determine the database
if [ -f "$ENV_FILE" ]; then
  source "$ENV_FILE"
  if [ -n "$PGHOST" ] && [ -n "$PGPORT" ] && [ -n "$PGDATABASE" ] && [ -n "$PGUSER" ]; then
    echo "Testing PgBouncer connection..."
    PGPASSWORD="$PGPASSWORD" psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDATABASE" -c "SELECT 'PgBouncer connection OK' as status;" 2>/dev/null || echo "Connection test failed"
  fi
fi

echo "Update complete for $SERVICE_NAME"