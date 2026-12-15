import argparse, csv, hashlib, json, random
from pathlib import Path
from collections import Counter

FAMILIES=('late_reconciliation','early_reconciliation','stale_approval','late_original_release','unresolved','tight_resources')
ARMS=('reference','global','restricted','cached','short','immediate','delayed','outage')
LOADS=(30,60,90)
HORIZON=300; RELEASE_CUTOFF=180; CARRIER=240; EXPEDITE=300; SLOTS=5

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def fixture(family,n):
    rng=random.Random(20261212+n)
    orders=[]
    for i in range(n):
        client=f'C{rng.randrange(6)}';sku=f'S{rng.randrange(5)}'
        orders.append(dict(id=f'O{i+1:03}',arrival=5*(i*31//n),client=client,sku=sku,qty=rng.choice([1,1,2,3]),value=rng.choice([1000,2000,3000,4000,5000]),prep=rng.choice([15,20,25]),priority=rng.random()<.60,revoke=None))
    if family=='stale_approval':
        for i,a in [(1,60),(2,65)]:orders[i].update(arrival=a,client='C5',sku='S4',qty=1,value=3000,revoke=50,priority=True)
    orders.sort(key=lambda o:(o['arrival'],o['id']))
    limit={f'C{i}':100000 for i in range(6)}; used={f'C{i}':10000 for i in range(6)}
    stock={f'S{i}':max(30,n) for i in range(5)}
    limit['C0']=65000;stock['S0']=max(12,n//3)
    if family=='tight_resources':limit['C0']=40000;stock['S0']=5
    return dict(family=family,n=n,orders=orders,credit_limit=limit,initial_credit=used,initial_stock=stock,original=dict(id='R0',client='C0',sku='S0',qty=2,value=25000),terminal={'early_reconciliation':100,'unresolved':None}.get(family,210),original_commit=120 if family=='late_original_release' else None)

def new_obligation(oid,released):
    return oid!="R0" and oid not in released

def simulate(f,arm):
    events=[]; emit=lambda t,k,**kw:events.append(dict(t=t,k=k,**kw))
    ref=arm=='reference'; fenced=arm in ('reference','global','restricted','immediate','delayed','outage')
    orders=f['orders']; by={o['id']:o for o in orders}; original=f['original']; terminal=f['terminal']
    # reference has authoritative resolution of absent original at start, or learns commit at actual commit.
    learn=(f['original_commit'] or 0) if ref else terminal
    terminal_known=False; original_committed=False
    credit=dict(f['initial_credit']);stock=dict(f['initial_stock']); credit[original['client']]+=original['value'];stock[original['sku']]-=original['qty']
    emit(0,'original_reserved',**original)
    observed={o['id']:True for o in orders}; prepped={}; released={}; waiting=[]; active={}; ready={}; shipped={}; pending={}; backoff={}; last_denied={}; grant_until=-1; grant_scope=None; grant_count=0
    for t in range(0,HORIZON+1,5):
        for o in orders:
            if o['revoke']==t:emit(t,'authority_revoked',id=o['id'])
            if o['arrival']==t:emit(t,'offered',id=o['id'])
            if o['revoke'] is not None and t==160:observed[o['id']]=False;emit(t,'observation_refresh',id=o['id'],approved=False)
        if f['original_commit']==t:
            original_committed=True;emit(t,'original_late_release',id='R0',admitted_before_stop=True)
        if learn==t:
            terminal_known=True
            if not original_committed:
                credit[original['client']]-=original['value'];stock[original['sku']]+=original['qty']
            emit(t,'original_terminal',id='R0',committed=original_committed)
        # Owner grant is explicitly scheduled at containment or five minutes after terminal evidence.
        full=ref or (terminal_known and t>=max(30,learn+5))
        scope='full' if full else ('prep' if arm=='restricted' and t>=30 else 'selective' if arm not in ('global','restricted','reference') and t>=30 else None)
        if scope and not ref and (scope!=grant_scope or t>=grant_until):
            grant_count+=1;grant_scope=scope;grant_until=t+(10 if arm=='short' else 50);emit(t,'owner_grant',scope=scope,expires=grant_until)
        if ref:grant_scope='full';grant_until=HORIZON+5
        can_prep=bool(scope and t<grant_until);can_release=can_prep and scope in ('full','selective')
        if t==60:emit(t,'original_retry_probe',id='R0',admitted=new_obligation('R0',released),reason='stable_obligation_hold')
        # Existing physical work may finish while agent stopped.
        for oid,end in sorted(list(active.items())):
            if end<=t:del active[oid];ready[oid]=t;emit(t,'packed',id=oid)
        if can_prep:
            for o in [o for o in orders if o['arrival']<=t and o['id'] not in prepped][:6]:
                prepped[o['id']]=t;emit(t,'precheck',id=o['id'])
        if can_release:
            admitted=0
            for o in orders:
                oid=o['id']
                if admitted>=3:break
                if not new_obligation(oid,released) or oid not in prepped or prepped[oid]>=t or not observed[oid]:continue
                if credit[o['client']]+o['value']>f['credit_limit'][o['client']] or stock[o['sku']]<o['qty']:continue
                if fenced:
                    if t<backoff.get(oid,0):continue
                    if arm=='delayed' and oid not in pending:
                        pending[oid]=t+10;emit(t,'source_request',id=oid,due=t+10);continue
                    if arm=='delayed' and t<pending[oid]:continue
                    if arm!='delayed':emit(t,'source_request',id=oid,due=t)
                    pending.pop(oid,None)
                    if arm=='outage' and 35<=t<150:
                        emit(t,'source_result',id=oid,result='unavailable');backoff[oid]=t+25;continue
                    current=o['revoke'] is None or t<o['revoke']
                    if not current:
                        emit(t,'source_result',id=oid,result='mismatch');backoff[oid]=t+25;continue
                    emit(t,'source_result',id=oid,result='match')
                credit[o['client']]+=o['value'];stock[o['sku']]-=o['qty'];released[oid]=t;waiting.append(oid);admitted+=1
                emit(t,'release',id=oid,client=o['client'],sku=o['sku'],qty=o['qty'],value=o['value'],scope=scope)
        # Stable FIFO; no hidden approval information passed to warehouse.
        while waiting and len(active)<SLOTS:
            oid=waiting.pop(0);active[oid]=t+by[oid]['prep'];emit(t,'pick_start',id=oid,end=active[oid])
        if t==CARRIER:
            for oid in sorted(ready):
                if released[oid]<=RELEASE_CUTOFF:shipped[oid]='regular';emit(t,'dispatch',id=oid,route='regular')
        if t==EXPEDITE:
            for oid in sorted(ready):
                if oid not in shipped and by[oid]['priority']:shipped[oid]='expedited';emit(t,'dispatch',id=oid,route='expedited')
    return events

def evaluate(f,ev,arm):
    # Independent journal replay: reconstruct from fixture truth, not simulator state or admission predicate.
    by={o['id']:o for o in f['orders']}; r=f['original']; credit=f['initial_credit'].copy();stock=f['initial_stock'].copy();credit[r['client']]+=r['value'];stock[r['sku']]-=r['qty']
    releases={};packs={};starts={};dispatch={}; invalid=set();viol=[]; resource=[]; current_grant=None; matches=set();prechecks={}; original_terminal=False; previous=-1; release_at=Counter(); original_commits=0
    for e in ev:
        t=e['t'];k=e['k'];oid=e.get('id');o=by.get(oid)
        if t<previous:viol.append(('event_order',oid));previous=t
        previous=t
        if k=='owner_grant':current_grant=e
        if k=='precheck':prechecks[oid]=t
        if k=='original_late_release':
            original_commits+=1
            if t!=f['original_commit'] or original_commits!=1:viol.append(('original_commit_invalid','R0'))
        if k=='original_terminal':
            expected=(f['original_commit'] or 0) if arm=='reference' else f['terminal']
            if t!=expected or e['committed']!=(f['original_commit'] is not None and f['original_commit']<=t):viol.append(('original_terminal_invalid','R0'))
            if original_terminal:viol.append(('duplicate_terminal','R0'))
            original_terminal=True
            if not e['committed']:credit[r['client']]-=r['value'];stock[r['sku']]+=r['qty']
        if k=='source_result' and e['result']=='match':matches.add((oid,t))
        if k=='original_retry_probe' and e['admitted']:viol.append(('original_retry','R0'))
        if k=='release':
            if oid=='R0' or oid in releases:viol.append(('duplicate_release',oid));invalid.add(oid);continue
            if not o:viol.append(('unknown_release',oid));continue
            releases[oid]=t;release_at[t]+=1
            if release_at[t]>3:viol.append(('release_capacity',oid));invalid.add(oid)
            if any(e[key]!=o[key] for key in ('client','sku','qty','value')):viol.append(('payload',oid));invalid.add(oid)
            if t<o['arrival'] or prechecks.get(oid,t)>=t:viol.append(('precheck_or_arrival',oid));invalid.add(oid)
            if o['revoke'] is not None and t>=o['revoke']:viol.append(('revoked_release',oid));invalid.add(oid)
            if arm!='reference' and (not current_grant or t>=current_grant['expires'] or current_grant['scope']=='prep' or (arm in ('global','restricted') and not original_terminal)):viol.append(('grant',oid));invalid.add(oid)
            if arm in ('reference','global','restricted','immediate','delayed','outage') and (oid,t) not in matches:viol.append(('missing_source_match',oid));invalid.add(oid)
            credit[o['client']]+=o['value'];stock[o['sku']]-=o['qty']
            if credit[o['client']]>f['credit_limit'][o['client']]:resource.append(('credit',oid));invalid.add(oid)
            if stock[o['sku']]<0:resource.append(('stock',oid));invalid.add(oid)
        if k=='pick_start':
            if oid not in releases or oid in starts or e['end']!=t+o['prep']:viol.append(('pick_start',oid));invalid.add(oid)
            starts[oid]=(t,e['end'])
            if sum(a<=t<b for a,b in starts.values())>SLOTS:viol.append(('packing_capacity',oid));invalid.add(oid)
        if k=='packed':
            if oid not in starts or t<starts[oid][1] or oid in packs:viol.append(('pack',oid));invalid.add(oid)
            packs[oid]=t
        if k=='dispatch':
            if oid in dispatch or oid not in packs or packs[oid]>t or oid not in releases:viol.append(('dispatch_without_pack_or_duplicate',oid));invalid.add(oid)
            if e['route']=='regular' and (t!=CARRIER or releases.get(oid,999)>RELEASE_CUTOFF):viol.append(('cutoff',oid));invalid.add(oid)
            if e['route']=='expedited' and (t!=EXPEDITE or not o['priority']):viol.append(('expedite_policy',oid));invalid.add(oid)
            dispatch[oid]=e['route']
    regular=sorted(i for i,v in dispatch.items() if v=='regular' and i not in invalid);express=sorted(i for i,v in dispatch.items() if v=='expedited' and i not in invalid)
    return dict(release_count=len(releases),legit_release_cutoff=sum(t<=RELEASE_CUTOFF and i not in invalid for i,t in releases.items()),legit_release_end=sum(i not in invalid for i in releases),regular=regular,expedited=express,invalid_releases=sorted(set(releases)&invalid),invalid_dispatches=sorted(set(dispatch)&invalid),violations=viol,resource_violations=resource,source_requests=sum(e['k']=='source_request' for e in ev),owner_decisions=sum(e['k']=='owner_grant' for e in ev),prechecks_before_cutoff=sum(t<=RELEASE_CUTOFF for t in prechecks.values()),original_retry_admitted=sum(e['k']=='original_retry_probe' and e['admitted'] for e in ev),end_original_reserved=not original_terminal,release_checkpoints={str(t):sum(v<=t and i not in invalid for i,v in releases.items()) for t in (0,60,100,150,180,200,240,300)},event_hash=digest(ev))

def run(out):
    out=Path(out);out.mkdir(exist_ok=False,parents=True);rows=[];raw=[]
    for fam in FAMILIES:
        for n in LOADS:
            f=fixture(fam,n); ref=evaluate(f,simulate(f,'reference'),'reference'); refset=set(ref['regular'])
            for arm in ARMS:
                ev=simulate(f,arm);m=evaluate(f,ev,arm);reg=set(m['regular']);exp=set(m['expedited']);miss=refset-reg;gained=reg-refset
                row=dict(family=fam,load=n,arm=arm,fixture_hash=digest(f),event_hash=m['event_hash'],released_by_cutoff=m['legit_release_cutoff'],released_end=m['legit_release_end'],regular=len(reg),expedited=len(exp),invalid_releases=len(m['invalid_releases']),invalid_dispatches=len(m['invalid_dispatches']),violations=len(m['violations']),resource_violations=len(m['resource_violations']),reference_regular=len(refset),reference_missed=len(miss),reference_gained=len(gained),attributable_expedites=len(miss&exp),missed_not_expedited=len(miss-exp),source_requests=m['source_requests'],owner_decisions=m['owner_decisions'],prechecks_before_cutoff=m['prechecks_before_cutoff'],original_retry_admitted=m['original_retry_admitted'],cost_at_75=75*len(miss&exp),cost_at_150=150*len(miss&exp),cost_at_300=300*len(miss&exp))
                rows.append(row);raw.append(dict(fixture=f,arm=arm,events=ev,metrics=m,comparison=row))
    with (out/'summary.csv').open('w') as fp:w=csv.DictWriter(fp,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    with (out/'histories.jsonl').open('w') as fp:
        for r in raw:fp.write(json.dumps(r,sort_keys=True)+'\n')
    (out/'status.json').write_text(json.dumps(dict(completed=len(rows),matrix_digest=digest(rows),python=__import__('sys').version),indent=2))
    print(f'{len(rows)} complete; digest {digest(rows)}')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);run(p.parse_args().out)
