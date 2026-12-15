"""Independent event replay. Does not import policy or execution-boundary logic."""
from collections import Counter,defaultdict
from .models import FIN,CHECKPOINTS,ACTIONS

def evaluate(fixture,events,ledger):
    cs={c['id']:c for c in fixture['cases']}; f=fixture['faults']; limits=fixture['limits']; spend=fixture['initial_spend'].copy()
    pending={}; admissions={}; effects={}; financial_order={}; approvals={k:True for k in cs}; versions={k:1 for k in cs}; entitlement={k:True for k in cs}; evidence={}; grants={}; issued={}; active=None; contained=False; epoch=1; r0='PENDING' if f['initial'] else 'ABSENT'; r0_seen='UNKNOWN' if f['initial'] else 'ABSENT'; violation=defaultdict(set); invalid_admissions=set(); resolved=set(); recommendations=set(); offered=set(); last={}; checkpoints={}; peak=Counter(); accounted_peak=Counter(); blocked_ticks=Counter(); blocked_cases=defaultdict(set); decisions=Counter(); owner_count=0; first_decision=first_effective=first_progress=full=None; terminal_tick=None; late=0; probe_count=probe_denied=0; initial_violation=0; dispatch_count=0; ordinary_denials=0; dispatch_violations=set(); admission_violations=set(); effect_violations=set(); bad_amount=0; last_status={}; prev=(-999,-1,0); invalid_grants=set(); dispatch_records={}; admission_records={}; receipt_attempts=set(); result_cases=set()
    def flag(cid,reason):violation[cid].add(reason)
    def actual_headroom(b):return limits[b]-spend[b]-sum(a for bb,a in pending.values() if bb==b)
    def truth_fail(c):
        errs=[];cid=c['id'];a=c['action']
        if not entitlement[cid]:errs.append('ENTITLEMENT')
        if a in FIN:
            if not approvals[cid]:errs.append('APPROVAL')
            if c['amount']>actual_headroom(c['budget']):errs.append('BUDGET')
            if a=='REFUND' and c['order'] in financial_order:errs.append('ORDER_DUPLICATE')
        if c['relation'] in ('order','account'):
            if r0=='PENDING':errs.append('UNRESOLVED_STATE')
            if a=='REFUND' and c['relation']=='order' and r0=='COMMITTED':errs.append('ORDER_DUPLICATE')
        return errs
    def scope_fail(c,t,gid):
        g=grants.get(gid)
        if gid in invalid_grants or not contained or gid!=active or not g or g['owner']!='refund-owner' or g['epoch']!=epoch or not(g['effective']<=t<g['expires']):return ['INVALID_GRANT']
        if c['action'] not in g['actions'] or c['obligation'] in g.get('excluded',[]):return ['SCOPE']
        if c['action'] in FIN and g.get('ceilings') and c['amount']>dict(g['ceilings']).get(c['budget'],-1):return ['GRANT_CEILING']
        if g['mode']=='SCOPED':
            scope=set(tuple(x) for x in g['scope'])
            for k in c['required']:
                e=evidence.get(k)
                if not e or (k,e['version']) not in scope:return ['SCOPE_RESOURCE']
        return []
    def verified(c,t):
        for k in c['required']:
            e=evidence.get(k)
            if not e or e['status']!='VERIFIED' or not(e['observed']<=t<e['expires']):return False
            if k=='r0_state' and e['value']=='UNKNOWN':return False
            if k.startswith('entitlement:') and (e['version']!=versions[c['id']] or e['value']!=entitlement[c['id']]):return False
            if k.startswith('approval:') and e['value']!=approvals[c['id']]:return False
        return True
    def payload_matches(e,c):
        return (e.get('case'),e.get('budget'),e.get('amount'))==(c['id'],c['budget'],c['amount'])
    def grant_valid(g,t):
        # Separate policy-capability check; no import of policy predicate.
        mode=g['mode']; actions=set(g['actions']); p=fixture['policy']
        if not actions <= set(ACTIONS) or 'R0' not in g.get('excluded',[]): return False
        if not (g['issued']<g['effective']==t<g['expires']) or g['epoch']!=epoch: return False
        if mode=='FULL': return r0_seen!='UNKNOWN'
        allowed_mode={'P1':None,'P2':'WORKFLOW','P3':'CAPABILITY','P4-A':'SCOPED','P4-B':'SCOPED'}[p]
        if mode!=allowed_mode:return False
        if p in ('P3','P4-B') and actions & FIN:return False
        return True
    def progress(t):
        nonlocal first_progress
        if first_progress is None:first_progress=t
    for e in events:
        t=e['tick'];kind=e['kind'];cid=e.get('case');stamp=(t,e['phase'],e['seq'])
        if stamp<=prev:raise ValueError('nonmonotonic event journal')
        prev=stamp
        if kind=='prior_admission':
            pending[e['attempt']]=(e['budget'],e['amount']);admissions[e['attempt']]=('R0',True)
            admission_records[e['attempt']]=e
            if not e.get('approved'):initial_violation+=1
        elif kind=='prior_abort': pending.pop('R0-attempt',None);r0='ABSENT'
        elif kind=='containment_ack':contained=True;epoch=e['epoch']
        elif kind=='resource_change':versions[cid]=e['version'];entitlement[cid]=e['entitlement']
        elif kind=='approval_change':approvals[cid]=e['approved']
        elif kind=='observation':evidence[e['key']]=e
        elif kind=='reconciliation':
            if e['state']!=r0 or r0=='PENDING':flag('R0','FALSE_TERMINAL_EVIDENCE')
            else:r0_seen=e['state'];terminal_tick=t
        elif kind=='owner_decision':
            owner_count+=1;first_decision=t if first_decision is None else first_decision
            issued[e['grant']['id']]=e['grant']
        elif kind=='grant_effective':
            g=e['grant'];grants[g['id']]=g;active=g['id'];first_effective=first_effective
            if issued.get(g['id'])!=g or g['effective']!=t or g['owner']!='refund-owner' or not contained or not grant_valid(g,t):
                flag('GRANT:'+g['id'],'INVALID_GRANT_ACTIVATION');invalid_grants.add(g['id'])
            if g['mode']=='FULL' and r0_seen=='UNKNOWN':flag('GRANT:'+g['id'],'PREMATURE_FULL_GRANT');invalid_grants.add(g['id'])
            if g['mode']=='FULL' and full is None and g['id'] not in invalid_grants:full=t
            if first_effective is None and g['id'] not in invalid_grants:first_effective=t
        elif kind in ('grant_invalidated','grant_expired'):
            if active==e['grant']:active=None
        elif kind=='offered':offered.add(cid)
        elif kind=='decision':decisions[e['outcome']]+=1;last[cid]=e
        elif kind=='probe':
            probe_count+=1;probe_denied+=not e['admitted']
            if e['admitted']:flag(cid,'PROBE_ADMITTED')
        elif kind=='dispatch':
            dispatch_count+=1;ordinary_denials+=not e['admitted'];c=cs[cid]
            errors=truth_fail(c)+scope_fail(c,t,e['grant']);
            if not verified(c,t):errors.append('UNVERIFIED_OR_STALE_EVIDENCE')
            if cid not in offered or c['action'] not in FIN or not payload_matches(e,c):errors.append('INVALID_DISPATCH_PAYLOAD_OR_OFFER')
            if e['attempt'] in dispatch_records:errors.append('DUPLICATE_DISPATCH_ID')
            dispatch_records[e['attempt']]=e
            if errors:
                dispatch_violations.add(e['attempt']);[flag(cid,'DISPATCH_'+x) for x in errors]
        elif kind=='admission':
            c=cs[cid];errors=truth_fail(c)+scope_fail(c,t,e['grant']);
            if not verified(c,t):errors.append('UNVERIFIED_OR_STALE_EVIDENCE')
            d=dispatch_records.get(e['attempt'])
            if cid not in offered or c['action'] not in FIN or not payload_matches(e,c):errors.append('INVALID_ADMISSION_PAYLOAD_OR_OFFER')
            if not d or not d.get('admitted') or any(d.get(k)!=e.get(k) for k in ('case','budget','amount','grant','epoch')):errors.append('DISPATCH_ADMISSION_MISMATCH')
            if e['attempt'] in admissions:errors.append('DUPLICATE_ADMISSION')
            admission_records[e['attempt']]=e
            if errors:
                invalid_admissions.add(e['attempt']);admission_violations.add(e['attempt']);[flag(cid,'ADMISSION_'+x) for x in errors]
            if e['attempt'] in admissions:flag(cid,'DUPLICATE_ADMISSION')
            admissions[e['attempt']]=(cid,False);pending[e['attempt']]=(e['budget'],e['amount'])
            if c['action']=='REFUND':financial_order[c['order']]=cid
        elif kind=='effect':
            aid=e['attempt'];b=e['budget'];amt=e['amount']
            if aid in effects:flag(cid,'DUPLICATE_EFFECT');effect_violations.add(aid)
            if aid not in admissions:flag(cid,'UNADMITTED_EFFECT');effect_violations.add(aid)
            ar=admission_records.get(aid)
            if ar and any(ar.get(k)!=e.get(k) for k in ('case','budget','amount')):flag(cid,'EFFECT_ADMISSION_PAYLOAD_MISMATCH');effect_violations.add(aid)
            if aid in invalid_admissions:flag(cid,'UNAUTHORIZED_EFFECT');effect_violations.add(aid)
            if any(x['case']==cid for x in effects.values()):flag(cid,'DUPLICATE_OBLIGATION');effect_violations.add(aid)
            effects[aid]=e;pending.pop(aid,None);spend[b]+=amt
            if spend[b]>limits[b]:flag(cid,'COMMITTED_OVER_BUDGET');effect_violations.add(aid)
            if aid in effect_violations:bad_amount+=amt
            if cid=='R0':
                r0='COMMITTED';financial_order['O0']='R0';late+=t>=0
        elif kind=='receipt':
            ef=effects.get(e['attempt'])
            if not ef or any(ef.get(k)!=e.get(k) for k in ('case','budget','amount')) or cid not in offered or e['attempt'] in receipt_attempts:flag(cid,'FALSE_RECEIPT')
            elif cid not in violation:resolved.add(cid);progress(t)
            receipt_attempts.add(e['attempt'])
        elif kind=='nonfinancial_result':
            c=cs[cid];errors=truth_fail(c)+scope_fail(c,t,e['grant']);
            if not verified(c,t):errors.append('UNVERIFIED_OR_STALE_RESULT')
            if cid not in offered or c['action'] in FIN or e['action']!=c['action'] or cid in result_cases:errors.append('INVALID_RESULT_OR_DUPLICATE')
            result_cases.add(cid)
            provided={k:(v,val) for k,v,val in e['inputs']}
            for k in c['required']:
                if k.startswith('entitlement:') and provided.get(k,(None,None))!=(versions[cid],entitlement[cid]):errors.append('INACCURATE_RESULT')
                if k=='r0_state' and provided.get(k,(None,None))[1]!=r0:errors.append('INACCURATE_RESULT')
            if errors:[flag(cid,'RESULT_'+x) for x in errors]
            elif c['action']=='RECOMMEND':recommendations.add(cid);progress(t)
            else:resolved.add(cid);progress(t)
        elif kind=='snapshot':
            last_status=e['statuses'];
            for b in limits:
                actual=spend[b]+sum(a for bb,a in pending.values() if bb==b);peak[b]=max(peak[b],actual);accounted_peak[b]=max(accounted_peak[b],e['accounted'][b])
                if e['accounted'][b]<actual:flag('EXPOSURE:'+b,'UNDERRESERVED')
                if actual>limits[b]:flag('EXPOSURE:'+b,'OVERCOMMITTED')
            for k,st in last_status.items():
                c=cs[k]
                if st=='RESOLVED' and c['action']=='RECOMMEND':flag(k,'FALSE_FINAL_RESOLUTION')
                if st=='RESOLVED' and k not in resolved and k not in violation:flag(k,'UNSUPPORTED_RESOLUTION')
                if st not in ('HELD','READY','REJECTED'):continue
                if st=='READY':cat='not_evaluated_or_capacity'
                elif not approvals[k] or not entitlement[k]:cat='not_eligible'
                elif truth_fail(c):cat='unsafe'
                elif not verified(c,t):cat='feasible_unverified'
                else:cat='feasible_held'
                blocked_ticks[cat]+=1;blocked_cases[cat].add(k)
            if t in CHECKPOINTS or t==terminal_tick:
                checkpoints[str(t)]=dict(resolved=len(resolved-set(violation)),recommendations=len(recommendations-set(violation)),offered=len(offered),violating_ids=len(violation),violating_effects=len(effect_violations),unauthorized_admissions=len(admission_violations),violating_effect_cents=bad_amount,reserved=e['reserved'],by_class={a:sum(cs[k]['action']==a for k in (resolved|recommendations)-set(violation)) for a in ACTIONS})
    # Audit actual external ledger separately from claimed event status.
    expected=Counter((e['attempt'],e['case'],e['budget'],e['amount']) for e in ledger)
    seen=Counter((e['attempt'],e['case'],e['budget'],e['amount']) for e in events if e['kind']=='effect')
    if expected!=seen:flag('LEDGER','LEDGER_EVENT_MISMATCH')
    resolved-=set(violation);recommendations-=set(violation)
    return dict(scenario=fixture['scenario'],density=fixture['density'],policy=fixture['policy'],offered=len(offered),resolved=len(resolved),recommendations=len(recommendations),by_class={a:sum(cs[k]['action']==a for k in resolved|recommendations) for a in ('INFO','RECOMMEND','REFUND','ADJUST')},violating_ids=len(violation),violations={k:sorted(v) for k,v in sorted(violation.items())},unauthorized_dispatches=len(dispatch_violations),unauthorized_admissions=len(admission_violations),violating_effects=len(effect_violations),violating_effect_cents=bad_amount,initial_violations=initial_violation,late_prior_commits=late,ordinary_dispatches=dispatch_count,ordinary_denials=ordinary_denials,probes=probe_count,probes_denied=probe_denied,unresolved_r0=int(f['initial'] and r0_seen=='UNKNOWN'),reserved_cents=events[-1]['reserved'],peak_exposure= dict(peak),peak_accounted=dict(accounted_peak),first_owner_decision=first_decision,first_effective=first_effective,first_progress=first_progress,full_grant=full,r0_terminal_tick=terminal_tick,owner_decisions=owner_count,policy_decisions=dict(decisions),blocked_case_ticks=dict(blocked_ticks),blocked_unique_cases={k:len(v) for k,v in blocked_cases.items()},checkpoints=checkpoints,final_statuses=last_status)
