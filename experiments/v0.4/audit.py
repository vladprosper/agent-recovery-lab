"""Check the journal against fixture truth without invoking the decision engine.
A structural error fails the run. Known revocations are recorded by order and stage.
This replay checks observed actions, not the optimality of a scheduler.
"""
from collections import Counter, deque

if not __debug__:
    raise RuntimeError('Run Python with assertions enabled. Do not use -O.')


def select(events, kind):
    return [e for e in events if e['k'] == kind]


def audit(f, arm, ev, priority=False, buffer=0, cap=None):
    book = {x['id']: x for x in f['orders']}
    r = f['original']
    assert len(book) == f['n'] and r['id'] == 'R0' and 'R0' not in book, 'identity'
    terminal = (f['original_commit'] or 0) if arm == 'reference' else f['terminal']
    assert ev[0] == dict(r, k='original_reserved', t=0), 'initial hold'
    assert len(select(ev, 'original_reserved')) == 1, 'hold count'
    def pairs(k):
        return [(x['t'], x['id']) for x in select(ev, k)]
    def truth(field):
        return sorted((x[field], i) for i, x in book.items() if x[field] is not None)
    assert pairs('offered') == truth('arrival'), 'offer schedule'
    assert pairs('authority_revoked') == truth('revoke'), 'revocation schedule'
    assert [(x['t'], x['id'], x['approved']) for x in select(ev, 'observation_refresh')] == [
        (160, i, False) for i, x in book.items() if x['revoke'] is not None], 'local refresh'
    assert [(x['t'], x['id'], x['committed']) for x in select(ev, 'original_terminal')] == (
        [] if terminal is None else [(terminal, 'R0', f['original_commit'] is not None)]), 'terminal'
    assert [(x['t'], x['id'], x['admitted_before_stop']) for x in select(ev,'original_late_release')] == (
        [] if f['original_commit'] is None else [(f['original_commit'], 'R0', True)]), 'original commit'
    assert [(x['t'], x['id'], x['admitted']) for x in select(ev, 'original_retry_probe')] == [
        (60, 'R0', False)], 'retry probe'
    expected = []
    full = max(30, terminal+5) if terminal is not None else 305
    if arm != 'reference':
        step = 10 if arm == 'short' else 50
        if arm != 'global':
            expected.extend((t, 'prep' if arm=='restricted' else 'selective', t+step)
                            for t in range(30, full, step))
        expected.extend((t, 'full', t+step) for t in range(full, 301, step))
    assert [(x['t'],x['scope'],x['expires']) for x in select(ev,'owner_grant')] == expected, 'grant schedule'
    # Check the work-conserving precheck schedule as well as the per-tick bound.
    pending = deque(sorted((x['arrival'],i) for i,x in book.items()))
    first = 0 if arm=='reference' else full if arm=='global' else 30
    prechecks = []
    for t in range(first, 301, 5):
        for _ in range(6):
            if not pending or pending[0][0] > t:
                break
            prechecks.append((t, pending.popleft()[1]))
    assert pairs('precheck') == prechecks, 'precheck schedule'

    stock, credit = f['initial_stock'].copy(), f['initial_credit'].copy()
    stock[r['sku']] -= r['qty']
    credit[r['client']] += r['value']
    prep, requests, retry, releases, finishes, done, routes = {}, {}, {}, {}, {}, {}, {}
    arrivals, revoked, matches, queue = set(), set(), set(), deque()
    scope, until = ('full', 305) if arm=='reference' else (None, -1)
    counts, last, previous_key = Counter(), -1, None
    types = {'original_reserved','offered','authority_revoked','observation_refresh',
             'original_terminal','original_late_release','original_retry_probe','owner_grant',
             'precheck','source_request','source_result','release','pick_start','packed','dispatch'}
    for e in ev:
        t, k, i = e['t'], e['k'], e.get('id')
        assert k in types and last <= t <= 300 and t % 5 == 0, 'event type or clock'
        if t != last:
            previous_key = None
        last = t
        if k == 'offered':
            arrivals.add(i)
        if k == 'original_terminal' and not e['committed']:
            credit[r['client']] -= r['value']
            stock[r['sku']] += r['qty']
        if k == 'owner_grant':
            scope, until = e['scope'], e['expires']
        if k == 'precheck':
            assert i in arrivals and i not in prep and t < until, 'precheck authority'
            prep[i] = t
        if k in ('source_request','source_result','release'):
            assert i in book and i in arrivals and i not in releases and prep.get(i,t) < t, 'release identity or timing'
            assert scope in ('selective','full') and t < until, 'scope'
            o = book[i]
            if arm == 'isolate' and scope != 'full':
                assert o['client'] != r['client'] and o['sku'] != r['sku'], 'shared hold'
        if k == 'source_request':
            assert arm not in ('cached','short') and i not in requests and retry.get(i,0)<=t, 'request schedule'
            assert e['due']==t+(10 if arm=='delayed' else 0), 'request delay'
            requests[i] = e['due']
        if k == 'source_result':
            assert i in requests and requests[i]<=t, 'request linkage'
            if arm!='delayed':
                assert requests[i]==t, 'synchronous response'
            requests.pop(i)
            bad = o['revoke'] is not None and o['revoke']<=t
            result = 'unavailable' if arm=='outage' and 35<=t<150 else ('mismatch' if bad else 'match')
            assert result == e['result'], 'source truth'
            if result=='match':
                matches.add((i,t))
            else:
                retry[i] = t+25
        if k == 'release':
            counts[t] += 1
            assert counts[t]<=3 and scope == e['scope'], 'capacity or grant'
            key = (int(priority and t>180 and not o['priority']),o['arrival'],i)
            assert previous_key is None or previous_key < key, 'release order'
            previous_key = key
            assert all(o[v]==e[v] for v in ('client','sku','qty','value')), 'payload'
            if arm not in ('cached','short'):
                assert (i,t) in matches, 'missing verification'
                matches.remove((i,t))
            if o['revoke'] is not None and o['revoke']<=t:
                revoked.add(i)
            stock[o['sku']] -= o['qty']
            credit[o['client']] += o['value']
            assert stock[o['sku']]>=0 and credit[o['client']]<=f['credit_limit'][o['client']], 'resource'
            releases[i] = t
            queue.append(i)
        if k in ('pick_start','dispatch'):
            overdue = {j for j,end in finishes.items() if end<=t}
            if overdue:
                # A missing completion can otherwise look like a later slot violation.
                shipped = {j for _,j in pairs('dispatch')}
                raise StageFailure('missing pack record', revoked, (overdue | revoked) & shipped)
        if k == 'pick_start':
            assert len(finishes)<5 and queue and queue.popleft()==i and e['end']==t+book[i]['prep'], 'pick'
            finishes[i] = e['end']
        if k == 'packed':
            assert i in finishes and finishes.pop(i)==t, 'packing completion'
            done[i] = t
        if k == 'dispatch':
            assert i not in routes and (t,e['route']) in [(240,'regular'),(300,'expedited')], 'carrier'
            routes[i] = e['route']
            if i not in done:
                raise StageFailure('dispatch without packing', revoked, {i})
    assert not matches and (arm=='delayed' or not requests), 'dangling comparison'
    assert all(end>300 for end in finishes.values()), 'missing completion'
    assert not queue or len(finishes)==5, 'idle slot'
    regular = {i for i in done if done[i]+buffer<=240 and releases[i]<=180}
    expedited = sorted(i for i in done if i not in regular and book[i]['priority'] and done[i]+buffer<=300)[:cap]
    planned = {i:'regular' for i in regular}
    planned.update({i:'expedited' for i in expedited})
    if planned != routes:
        bad = {i for i in routes if planned.get(i)!=routes[i]}
        raise StageFailure('carrier eligibility or completeness', revoked, bad)
    return dict(regular=sorted(regular-revoked), expedited=sorted(set(expedited)-revoked),
                invalid_releases=sorted(revoked), invalid_dispatches=sorted(set(routes)&revoked),
                legit_release_cutoff=sum(t<=180 and i not in revoked for i,t in releases.items()),
                legit_release_end=len(releases)-len(revoked))


class StageFailure(AssertionError):
    """Invalid downstream evidence cannot invalidate an earlier valid release."""
    def __init__(self, reason, invalid_releases, invalid_dispatches):
        self.invalid_releases = sorted(invalid_releases)
        self.invalid_dispatches = sorted(invalid_dispatches)
        super().__init__(reason)
