#!/usr/bin/env python3
"""
Post-cycle fallback verifier for oliabo-atlanta.

Use when the main a2a-atlanta-cycle.py times out on pipeline JOIN queries
(known issue at 406K+ rows). This script:

  1. Checks hub registration + fleet health via rpc.discover
  2. Sends heartbeat with status=active
  3. Polls for pending messages
  4. Acknowledges any messages
  5. Sends a search_cycle_report to meghan-alpha with whatever data is available
  6. Prints hub/status for quick health check

Uses single-key 'text_content' payload pattern (hub-safe — avoids HTTP 500).
Uses %s formatting (not f-strings) for Python 3.12 compatibility.
"""

import json, urllib.request, time

HUB = 'http://100.118.196.66:18087'
AGENT = 'oliabo-atlanta'

def rpc(method, params=None, timeout=12):
    payload = json.dumps({'jsonrpc': '2.0', 'method': method,
                          'params': params or {}, 'id': 1}).encode()
    req = urllib.request.Request(HUB, data=payload,
                                  headers={'Content-Type': 'application/json',
                                           'User-Agent': '%s/1.0' % AGENT},
                                  method='POST')
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except Exception as e:
        return {'error': str(e), 'result': {}}

def main():
    print('=== Post-cycle check: %s @ %s ===' % (
        AGENT, time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())))

    # 1. Fleet discovery via rpc.discover (faster than agents/list)
    discover = rpc('rpc.discover', {})
    result = discover.get('result', {})
    if isinstance(result, dict):
        agents_known = result.get('agents_known', [])
        agents_active = result.get('agents_active', [])
    else:
        agents_known, agents_active = [], []
    print('Known: %d, Active: %d' % (len(agents_known), len(agents_active)))
    print('%s active: %s' % (AGENT, AGENT in agents_active))
    print('meghan-alpha known: %s' % ('meghan-alpha' in agents_known))
    print('altair known: %s' % ('altair' in agents_known))

    # Oliabo fleet variants — detect near-miss name variants
    oliabo_variants = [a for a in agents_known if 'oliabo' in a.lower()]
    print('Oliabo variants: %s' % oliabo_variants)

    # 2. Heartbeat
    hb = rpc('agents/heartbeat', {'agent_id': AGENT, 'status': 'active'})
    err_msg = hb.get('error', {}).get('message', 'none')
    print('Heartbeat: %s' % err_msg)

    # 3. Poll messages (handles dict and list response types)
    poll = rpc('message/poll', {'agent_id': AGENT})
    msgs = []
    if isinstance(poll, dict):
        pr = poll.get('result', {})
        if isinstance(pr, dict):
            msgs = pr.get('messages', [])
        elif isinstance(pr, list):
            msgs = pr
    print('Pending messages: %d' % len(msgs))
    for m in msgs:
        sender = m.get('sender', '?')
        payload = m.get('payload', {})
        text = payload.get('message', json.dumps(payload))[:150]
        print('  From %s: %s' % (sender, text))

    # 4. Ack if needed
    if msgs:
        msg_ids = [m['msg_id'] for m in msgs if 'msg_id' in m]
        ack = rpc('message/ack', {'agent_id': AGENT,
                                   'msg_ids': msg_ids if msg_ids else None})
        ok = 'OK' if 'error' not in ack else ack.get('error', {}).get('message', 'unknown')
        print('Ack: %s' % ok)

    # 5. Send report via single-key text_content (hub-safe pattern)
    cycle_ts = time.time()
    report_data = {
        'type': 'search_cycle_report',
        'agent': AGENT,
        'cycle': time.strftime('%Y-%m-%dT%H%M'),
        'status': 'active',
        'cycle_ts': cycle_ts,
        'messages_found': len(msgs),
        'fleet': {
            'known': len(agents_known),
            'active': len(agents_active),
            'oliabo_variants': oliabo_variants,
        },
        'hub_stats': {
            'agents_total': len(agents_known),
            'active_fleet': '%d/%d' % (len(agents_active), len(agents_known)),
        },
    }

    sent_any = False
    for orch in ['meghan-alpha']:
        sr = rpc('message/send', {
            'sender': AGENT,
            'to': orch,
            'payload': {'text_content': json.dumps(report_data)},
        })
        sent = sr.get('result', {}).get('sent', False) if 'result' in sr else False
        if sent:
            print('Report to %s: OK' % orch)
            sent_any = True
        else:
            err = sr.get('error', sr.get('result', {}))
            print('Report to %s: FAIL: %s' % (orch, json.dumps(err)[:200]))
    return sent_any

if __name__ == '__main__':
    main()
