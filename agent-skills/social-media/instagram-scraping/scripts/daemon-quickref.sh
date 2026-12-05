# IG Daemon Quick Reference

## Start
```
cd ~/.hermes/profiles/instagram-scraper
/usr/bin/python3 -B scripts/ig_daemon.py > logs/daemon.log 2>&1
```

## Kill all
```
kill -9 $(pgrep -f ig_daemon)
find . -name __pycache__ -exec rm -rf {} +
```

## Check status
```
tail -20 logs/daemon.log
ps aux | grep ig_daemon | grep -v grep
```

## A2A hub registration
Agent ID: `instagram-scraper`
Heartbeat interval: 60s
Report channel: `message/send` to altair and meghan-alpha

## Key constants (in ig_daemon.py)
SCRAPE_INTERVAL = 3600  # 60 min between scrape cycles (was 30s, raised for rate-limit)
A2A_HB_INTERVAL = 60    # heartbeat to hub every 60s

## Password verification
```
python3 -c "
with open('/home/successbrian/.hermes/profiles/instagram-scraper/.env') as f:
    for l in f:
        if 'IG_PASSWORD' in l:
            pw = l.split('=')[1].strip()
            print(f'Password length: {len(pw)}, starts with: {pw[:3]}, ends with: {pw[-3:]}')
"
```

## Session file location
~/.instaloader/instagrapi-session-nodeameghan.json

## Session test
```
python3 -c "
from instagrapi import Client
cl = Client(); cl.delay_range = [1, 3]
cl.load_settings('/home/successbrian/.instaloader/instagrapi-session-nodeameghan.json')
cl.login('nodeameghan', open('/home/successbrian/.hermes/profiles/instagram-scraper/.env').read().split('IG_PASSWORD=')[1].split()[0])
print(f'OK - UID: {cl.user_id}')
"
```

## Password
Account: nodeameghan
Password in .env (~/.hermes/profiles/instagram-scraper/.env)
