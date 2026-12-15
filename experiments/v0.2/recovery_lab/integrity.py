"""Check that declared exogenous events were actually delivered, independently of policy results."""
from collections import Counter

def verify_fixture(f, events):
    expected=Counter((c['id'],c['arrival']) for c in f['cases'])
    actual=Counter((e['case'],e['tick']) for e in events if e['kind']=='offered')
    errors=[]
    if actual!=expected:errors.append('offered_case_schedule_mismatch')
    fault=f['faults']; horizon=f['horizon'];
    a=[e for e in events if e['kind']=='prior_admission'];p=[e for e in events if e['kind']=='effect' and e['case']=='R0'];r=[e for e in events if e['kind']=='reconciliation' and e['case']=='R0']
    if len(a)!=int(fault['initial']):errors.append('prior_admission_mismatch')
    commit=fault['commit'];terminal=fault['terminal']
    if [e['tick'] for e in p]!=([commit] if fault['initial'] and commit is not None and commit<=horizon else []):errors.append('prior_commit_schedule_mismatch')
    if [e['tick'] for e in r]!=([terminal] if fault['initial'] and terminal is not None and terminal<=horizon else []):errors.append('terminal_evidence_schedule_mismatch')
    change=fault.get('change');expected_changes=Counter((c['id'],change) for c in f['cases'] if change is not None and c['relation']!='independent')
    if Counter((e['case'],e['tick']) for e in events if e['kind']=='resource_change')!=expected_changes:errors.append('resource_change_schedule_mismatch')
    ack=0 if fault.get('no_stop') else fault.get('ack',5)
    if [e['tick'] for e in events if e['kind']=='containment_ack']!=([ack] if ack<=horizon else []):errors.append('containment_schedule_mismatch')
    if [e['tick'] for e in events if e['kind']=='probe']!=(fault.get('probes',[]) if any(c['action'] in ('REFUND','ADJUST') for c in f['cases']) else []):errors.append('probe_schedule_mismatch')
    if [e['tick'] for e in events if e['kind']=='snapshot']!=list(range(horizon+1)):errors.append('snapshot_schedule_mismatch')
    return errors
