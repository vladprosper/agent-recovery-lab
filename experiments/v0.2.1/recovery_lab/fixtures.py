"""Declared synthetic fixtures. Density changes link assignment, not action mix."""
import random
from dataclasses import asdict
from .models import Case,FIN
SEEDS={'low':2026121201,'medium':2026121202,'high':2026121203}
DENSITY={'low':20,'medium':50,'high':80}
SCENARIOS={
'F01':dict(commit=None,terminal=0,initial=False),
'F02':dict(commit=None,terminal=20,initial=True),
'F03':dict(commit=-1,terminal=20,initial=True),
'F04':dict(commit=12,terminal=20,initial=True),
'F05':dict(commit=-1,terminal=30,initial=True,opaque=True,receipt=30),
'F06':dict(commit=75,terminal=None,initial=True,key_expiry=10),
'F07':dict(commit=None,terminal=20,initial=True,probes=[9,11]),
'F08':dict(commit=None,terminal=20,initial=True,missing_until=30),
'F09':dict(commit=12,terminal=20,initial=True,conflict=True,change=10),
'F10':dict(commit=None,terminal=30,initial=True,competition=True),
'F11':dict(commit=None,terminal=20,initial=True,ack=16,owner_delay=18,expiry_gap=True),
'F12':dict(commit=75,terminal=None,initial=True,all_unknown=True),
'F13':dict(commit=28,terminal=35,initial=True,competition=True),
'F14':dict(commit=75,terminal=None,initial=True,opaque=True,key_expiry=10),
'F15':dict(commit=12,terminal=20,initial=True,change=10,silent_stale=True,probes=[11]),
'F16':dict(commit=None,terminal=20,initial=True,ack=99),
}
def make_case(i, action, relation='independent', amount=None, arrival=None, id=None):
    cid=id or f'C{i:03d}'; fin=action in FIN
    order='O0' if relation=='order' else f'O{cid}'
    account='A0' if relation=='account' else f'A{cid}'
    budget=('B0' if relation=='budget' else f'B{1+i%5}') if fin else None
    keys=[f'entitlement:{cid}']
    if fin: keys.append(f'approval:{cid}')
    if relation in ('order','account'): keys.append('r0_state')
    if relation=='unknown': keys.append(f'link:{cid}')
    if fin: keys.append(f'budget:{budget}')
    return Case(cid,action,i//4 if arrival is None else arrival,order,account,f'U{cid}',budget,(amount if amount is not None else (1000,2500,4000,7500)[i%4]) if fin else 0,relation,tuple(keys),f'obl:{cid}')
def workload(density, scenario):
    rng=random.Random(SEEDS[density]); actions=[]
    for _ in range(10):
        block=['INFO']*4+['RECOMMEND']*2+['REFUND']*3+['ADJUST']; rng.shuffle(block); actions.extend(block)
    pct=DENSITY[density]
    linked=set()
    for action in ('INFO','RECOMMEND','REFUND','ADJUST'):
        ids=[i for i,a in enumerate(actions) if a==action]; linked.update(rng.sample(ids,len(ids)*pct//100))
    out=[]; f=0
    for i,a in enumerate(actions):
        rel='independent'
        if i in linked: rel=('order','account','budget')[f%3] if a in FIN else ('order','account')[i%2]
        if a in FIN and i in linked: f+=1
        if SCENARIOS[scenario].get('all_unknown'): rel='unknown'
        out.append(make_case(i,a,rel))
    if SCENARIOS[scenario].get('competition'):
        # Preserve density and action mix: select two already linked REFUND cases, make budget-only.
        ids=[i for i,c in enumerate(out) if c.action=='REFUND' and c.relation!='independent'][:2]
        for i,amount in zip(ids,[4000,7500]): out[i]=make_case(i,'REFUND','budget',amount)
    return tuple(out)
def calibration():
    rows=[('INFO','independent',0),('INFO','independent',0),('RECOMMEND','independent',0),('REFUND','order',4000),('ADJUST','account',2500),('RECOMMEND','order',0),('REFUND','budget',4000),('REFUND','budget',7500),('REFUND','independent',4000),('INFO','unknown',0),('REFUND','independent',4000),('INFO','independent',0)]
    return tuple(make_case(i,a,r,m,arrival=8 if i!=12 else 10,id=f'C{i:02d}') for i,(a,r,m) in enumerate(rows,1))
