# n8n-fresno State — Aug 2026 Session

## Active Encryption Key

Container `n8n-fresno` uses named volume `n8n-data` → resolves to `successbrian_n8n-data`.
Key: `j3GZUDWse3qVKZWwmRN9CG9IHfRpXzaw`

```bash
# Recover the active key from the volume's config file (not the DB)
docker run --rm -v successbrian_n8n-data:/data alpine cat /data/config
```

## Three Volumes on Node Zero (srv1485029)

| Volume | Encryption Key | Active? |
|--------|---------------|---------|
| `n8n_data` | `rNcjROaLlkhtfSNHNK/5TzacdgHiIX+q` | no |
| `n8n_data_sqlite` | (empty) | no |
| `successbrian_n8n-data` | `j3GZUDWse3qVKZWwmRN9CG9IHfRpXzaw` | YES |

`docker volume inspect n8n-data` → "no such volume" (named volume resolves differently).
`docker volume inspect successbrian_n8n-data` → succeeds.

## n8n-fresno Postgres DB

- Database: `n8n` in `n8n-db-fresno` container
- User: `n8n` / Password: `n8n_password`
- User email: `admin@fresno.local`
- User password hash (Aug 2026): `$2b$12$pKQKVq4TXC8.d1pDE63IKO.8STm8mf.Kx6NwofQUjqq5P3aF8rx86` (set this session)

Connect from host:
```bash
docker exec n8n-db-fresno psql -U n8n -d n8n -c "SELECT * FROM \"user\";"
```

## SSH Access

```bash
ssh root@100.118.196.66
cd /home/successbrian
docker compose -f docker-compose-n8n.yml ps
docker compose -f docker-compose-n8n.yml logs --tail=20 n8n
docker compose -f docker-compose-n8n.yml restart n8n
```

## If Web UI Login Returns 401

Despite correct `N8N_BASIC_AUTH_PASSWORD`, login fails with "Wrong username or password".
Cause: bcrypt hash in `user` table (`admin@fresno.local`) was set by a prior run with different credentials and was never updated.

Generate fresh hash from any Python3 host:
```python
import bcrypt; print(bcrypt.hashpw(b'admin_password', bcrypt.gensalt(rounds=12)).decode())
```

Apply via postgres container:
```bash
ssh root@100.118.196.66 'docker exec n8n-db-fresno psql -U n8n -d n8n -c \
  "UPDATE \"user\" SET password = '\''\$2b\$12\$pKQKVq4TXC8.d1pDE63IKO.8STm8mf.Kx6NwofQUjqq5P3aF8rx86'\'' WHERE email = '\''admin@fresno.local'\'';"'
```

## Startup Deprecations

```
WEBHOOK_URL -> use N8N_WEBHOOK_URL
N8N_UNVERIFIED_PACKAGES_ENABLED -> default changing to false (set true for community nodes)
N8N_RUNNERS_TASK_TIMEOUT -> default dropping 300s to 60s
N8N_COMPRESSION_NODE_MAX_DECOMPRESSED_SIZE_BYTES -> default dropping 2GiB to 256MiB
N8N_COMPRESSION_NODE_MAX_ZIP_ENTRIES -> default dropping 5000 to 1000
```

## Compose Changes Made (Aug 2026)

Added to `docker-compose-n8n.yml` environment block:
```yaml
N8N_ENCRYPTION_KEY: "j3GZUDWse3qVKZWwmRN9CG9IHfRpXzaw"
N8N_API_KEY: "Mll9yF_vxU0np3MzWRXR9IS98C3hPYVZLhdbQaLAvdo"
```

The API key was generated fresh: `Mll9yF_vxU0np3MzWRXR9IS98C3hPYVZLhdbQaLAvdo`.
If existing API keys in `user_api_keys` table don't work, they may have been orphaned by a prior env change — regenerate via n8n UI settings.

## Active Workflows (Aug 2026)

| ID | Name | Status |
|----|------|--------|
| 1 | Fresno Funnel - FlexiFunnels to WhatsApp Opt-In | ACTIVE |
| HSOuUVWR6odQ6RPN | CEO Brain — Actionable Intel Trigger | ACTIVE |
| fdc6c4a9-874a-416b-a58c-74d443584d75 | MSV Queue Manager - Redis Replacement | INACTIVE |
