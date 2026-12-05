### Hermes Gateway SEARXNG_URL Fix Procedure

**Problem**: Hermes gateway web_search tool calls failing with error `"SEARXNG_URL is not set"` in logs.

**Fix**: Add missing SEARXNG_URL environment variable to hermes-gateway service drop-in config and restart service.

**Steps**:
1. **Verify missing environment variable**:
   ```bash
   systemctl show hermes-gateway --property=Environment
   ```
   Look for `SEARXNG_URL` in the output. If missing, proceed.

2. **Add missing variable via drop-in config**:
   ```bash
   echo -e '[Service]\nEnvironment=SEARXNG_URL=http://100.118.196.66:8888/search' | sudo tee /etc/systemd/system/hermes-gateway.service.d/searxng.conf
   ```

3. **Apply changes**:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl restart hermes-gateway
   ```

4. **Verify fix**:
   ```bash
   journalctl -u hermes-gateway -n 10 --no-pager | grep -i searxng
   ```
   Should show no SEARXNG_URL errors in recent logs.

**Note**: The SEARXNG_URL value `http://100.118.196.66:8888/search` should match your internal SearXNG instance.