# Money Flow API — Implementation Reference (Aug 23, 2026)

## Project Structure
```
/home/successbrian/money_flow_api/
├── app/
│   ├── config.py          # Settings (DB URL, JWT, API port 8090)
│   ├── db.py              # asyncpg connection pool
│   ├── models.py          # Pydantic models (TransactionCreate, SystemRollup, etc.)
│   ├── auth.py            # API key generation, JWT, bcrypt
│   └── main.py            # FastAPI app with all endpoints
├── daily_snapshot.py      # Cron script (runs 00:05 daily)
├── requirements.txt       # fastapi, asyncpg, pydantic, python-jose, passlib, uvicorn
├── venv/                  # Virtual environment
└── requirements.txt
```

## Endpoints

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| GET | /health | None | Health check |
| POST | /api/v1/money_flow/transaction | X-API-Key | Log income/expense/profit |
| GET | /api/v1/money_flow/transactions | X-API-Key | List with filters |
| GET | /api/v1/dashboard/revenue | X-API-Key | System rollup (CEO view) |
| GET | /api/v1/dashboard/system/{system} | X-API-Key | Group detail (VP view) |
| GET | /api/v1/dashboard/stream/{stream} | X-API-Key | Stream detail (Operator view) |
| GET | /api/v1/dashboard/trends | X-API-Key | Historical trends |
| GET | /api/v1/dashboard/alerts | X-API-Key | Systems needing attention |
| POST | /api/v1/agents | None | Create agent + API key |
| GET | /api/v1/agents | None | List agents (keys hidden) |

## Agent API Keys Created (Aug 23)

| Agent | Systems | API Key |
|-------|---------|---------|
| trafficstreemz | trafficstreemz_platform | mf_z6RViFkqnTYb7MNc046Atrlc2sch1wqY6TQr46frawg |
| cryptostreemz | cryptostreemz_platform | mf_xht96s3yMRzNRLubv5oWyOMqh9aSloIy_ctUjCR7e38 |
| contactflowcrm | contactflowcrm | mf_mZDrZTB2USYM2uoErIedNhu_MurwX33-JtaL10T3fjI |
| gotbackup | gotbackup_mlm | mf_O49APTTo-NSa24hOGZn6EIGqU4fTLs9_Tu_-95FTXMI |
| oliabo-lead | oliabo_mlm | mf_T9wwUFlVfLTFFq6JoSYcOCnNQnLVvHBogRgFCLZtxYU |
| real-estate-lead | real_estate_investing | mf_9nHk9chPlMjAnNQLfr7uYJZu5nNLVzv3JoDnhu0dWC4 |
| trading-desk | trading_desk | mf_0T8kgS_FnwiYQfq_3B_QjTQTJZWnBdpnQN3jfG8HFag |
| monetization-specialist | affiliate_partnerships, content_audience | mf_3LVi3e-VRmiSkSUKi1DvKWUqf4OZdbRVcN82KpEsja4 |
| meghan | incubator | mf_kW260wTrvkrVlLWwMDHNGq3DT0x4tRtiLxgHhyR3iio |

## Running the API

```bash
# Activate venv
cd /home/successbrian/money_flow_api
source venv/bin/activate

# Run server
uvicorn app.main:app --host 0.0.0.0 --port 8090

# Test with TestClient (bypasses network)
python -c "
from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
headers = {'X-API-Key': 'mf_z6RViFkqnTYb7MNc046Atrlc2sch1wqY6TQr46frawg'}
print(client.get('/api/v1/dashboard/revenue', headers=headers).json())
"
```

## Cron Job

```
5 0 * * * cd /home/successbrian/money_flow_api && /home/successbrian/money_flow_api/venv/bin/python daily_snapshot.py >> /home/successbrian/logs/money_flow_snapshot.log 2>&1
```

Runs at 00:05 daily, captures yesterday's data across system/group/stream levels.