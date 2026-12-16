"""A fresh implementation of the three immediate-check paths in protocol.md.
The original engine is used only as a parity check. Times are minutes from 09:00.
"""
from collections import deque
from copy import deepcopy
from hashlib import sha256
from itertools import product

POLICIES = ('global', 'isolate', 'immediate')


def designs(fixtures):
    """Yield (design, input, priority-first, buffer, express limit, permutation)."""
    for key in sorted(fixtures):
        for priority, buffer, cap in product((False, True), (0, 10), (None, 6)):
            yield 'matrix', fixtures[key], priority, buffer, cap, 0
    for minute in (30, 60, 100, 150, 210, None):
        yield 'clock', dict(fixtures['late_reconciliation', 60], terminal=minute), False, 0, None, 0
    for seed in range(1, 31):
        f = deepcopy(fixtures['late_reconciliation', 90])
        slots = [o['arrival'] for o in f['orders']]
        f['orders'].sort(key=lambda o: sha256(f"v04|{seed}|{o['id']}".encode('ascii')).digest())
        for o, tick in zip(f['orders'], slots):
            o['arrival'] = tick
        f['orders'].sort(key=lambda o: (o['arrival'], o['id']))
        yield 'permutation', f, False, 0, None, seed


def simulate(f, policy, priority=False, buffer=0, cap=None):
    assert policy in POLICIES
    events = []
    def record(kind, **values):
        events.append(dict(k=kind, t=t, **values))

    orders, r = f['orders'], f['original']
    balance = {c: limit-f['initial_credit'][c] for c, limit in f['credit_limit'].items()}
    inventory = f['initial_stock'].copy()
    balance[r['client']] -= r['value']
    inventory[r['sku']] -= r['qty']
    prepared, released, picking, packed = {}, {}, {}, {}
    fifo, blocked, next_try, regular = deque(), set(), {}, set()
    full_at = max(30, f['terminal']+5) if f['terminal'] is not None else 305
    first = full_at if policy == 'global' else 30
    expires, t = -1, 0
    record('original_reserved', **r)
    for t in range(0, 301, 5):
        for o in orders:
            i = o['id']
            if o['revoke'] == t:
                record('authority_revoked', id=i)
            if o['arrival'] == t:
                record('offered', id=i)
            if t == 160 and o['revoke'] is not None:
                blocked.add(i)
                record('observation_refresh', id=i, approved=False)
        if t == f['original_commit']:
            record('original_late_release', id=r['id'], admitted_before_stop=True)
        if t == f['terminal']:
            committed = f['original_commit'] is not None
            if not committed:
                inventory[r['sku']] += r['qty']
                balance[r['client']] += r['value']
            record('original_terminal', id=r['id'], committed=committed)

        scope = 'full' if t >= full_at else 'selective'
        if t >= first and (t >= expires or t == full_at):
            expires = t+50
            record('owner_grant', scope=scope, expires=expires)
        if t == 60:
            record('original_retry_probe', id=r['id'], admitted=False,
                   reason='stable_obligation_hold')
        for i in sorted(list(picking)):
            if picking[i] == t:
                packed[i] = picking.pop(i)
                record('packed', id=i)
        if t >= first:
            waiting = [o['id'] for o in orders if o['arrival'] <= t and o['id'] not in prepared]
            for i in waiting[:6]:
                prepared[i] = t
                record('precheck', id=i)
            remaining = 3
            search = orders
            if priority and t > 180:
                search = sorted(orders, key=lambda o: not o['priority'])
            for o in search:
                i, c, s = o['id'], o['client'], o['sku']
                if remaining == 0:
                    break
                if i in released or i == r['id'] or i in blocked or prepared.get(i, t) >= t:
                    continue
                if policy == 'isolate' and t < full_at and (c == r['client'] or s == r['sku']):
                    continue
                if balance[c] < o['value'] or inventory[s] < o['qty'] or next_try.get(i, 0) > t:
                    continue
                record('source_request', id=i, due=t)
                if o['revoke'] is not None and t >= o['revoke']:
                    record('source_result', id=i, result='mismatch')
                    next_try[i] = t+25
                    continue
                record('source_result', id=i, result='match')
                balance[c] -= o['value']
                inventory[s] -= o['qty']
                released[i] = t
                fifo.append(o)
                remaining -= 1
                record('release', id=i, client=c, sku=s, value=o['value'], qty=o['qty'], scope=scope)
        while fifo and len(picking) < 5:
            o = fifo.popleft()
            picking[o['id']] = t+o['prep']
            record('pick_start', id=o['id'], end=t+o['prep'])
        if t == 240:
            regular = {i for i, end in packed.items() if end <= t-buffer and released[i] <= 180}
            for i in sorted(regular):
                record('dispatch', id=i, route='regular')
        if t == 300:
            express = sorted(o['id'] for o in orders if o['priority'] and
                             o['id'] not in regular and packed.get(o['id'], 999) <= t-buffer)
            for i in express[:cap]:
                record('dispatch', id=i, route='expedited')
    return events
