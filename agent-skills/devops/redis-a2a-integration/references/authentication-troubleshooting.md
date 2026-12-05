# Redis Authentication Troubleshooting

## Problem: redis-py 4.6.0+ fails with Redis 7.x ACL passwords

### Symptom
```
redis.exceptions.AuthenticationError: invalid username-password pair or user is disabled
```

### Root Cause
redis-py 7.x (and 4.6.0+) has compatibility issues with Redis 7.x ACL authentication. The library sends AUTH commands that don't match the ACL user format expected by Redis.

### Workarounds

#### Option 1: Use redis-cli wrapper (recommended)
Use `/home/successbrian/scripts/redis_client.py` which wraps redis-cli:
```python
from redis_client import RedisA2AClient
client = RedisA2AClient()
client.ping()  # Works reliably
```

#### Option 2: Use redis-py with connection pool
```python
import redis
from redis.credentials import UsernamePasswordCredentialProvider

cred_provider = UsernamePasswordCredentialProvider(
    username='default',
    password='your_password'
)
r = redis.Redis(credential_provider=cred_provider)
```

#### Option 3: Use traditional requirepass (not ACL)
Configure Redis with:
```
requirepass your_password
protected-mode no
```

### Redis Configuration for A2A
```
bind 0.0.0.0
port 6379
protected-mode no
requirepass RedisA2A2026SecurePass
daemonize yes
```

### Testing Connection
```bash
# From any node
redis-cli -h 100.118.196.66 -p 6379 -a 'RedisA2A2026SecurePass' PING
# Expected: PONG
```

### Password Reset Procedure
If authentication fails:
```bash
# 1. Connect to Redis
redis-cli

# 2. Set password on default user
ACL SETUSER default on >new_password ~* &* +@all

# 3. Restart Redis to apply requirepass config
sudo systemctl restart redis-server
```