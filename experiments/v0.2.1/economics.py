"""Scenario-based economic sensitivity, not empirical costs or a policy safety score.
Usage: python economics.py [--assumptions path.json] [--out path.csv]
Input assumptions JSON maps scenario labels to the fields in ASSUMPTIONS.
"""
import argparse,csv,json,math
from pathlib import Path
from collections import defaultdict,Counter
ROOT=Path(__file__).parent
ASSUMPTIONS={
 'low_cost':dict(recoverable=1.0,remediation_min=10,hourly=45,human_fraction=.05,decision_min=1,tick_minutes=.25,delay_per_case_hour={'INFO':2,'RECOMMEND':0,'REFUND':4,'ADJUST':3},check_cost=.001),
 'illustrative':dict(recoverable=.8,remediation_min=20,hourly=90,human_fraction=.25,decision_min=3,tick_minutes=1,delay_per_case_hour={'INFO':6,'RECOMMEND':3,'REFUND':12,'ADJUST':9},check_cost=.01),
 'high_cost':dict(recoverable=.2,remediation_min=60,hourly=150,human_fraction=.75,decision_min=5,tick_minutes=3,delay_per_case_hour={'INFO':12,'RECOMMEND':6,'REFUND':24,'ADJUST':18},check_cost=.10),
}

def load():
 return json.loads((ROOT/'extension_metrics.json').read_text())+json.loads((ROOT/'baseline_P1_P3_metrics_with_waiting.json').read_text())
def evaluate(m,a):
    """Actual count inputs; all price/time weights are supplied assumptions. Decimal-like output rounded only for export."""
    lost=m['violating_effect_cents']/100*(1-a['recoverable'])
    remediation=m['violating_effects']*a['remediation_min']/60*a['hourly']
    owner=m['owner_decisions']*a['human_fraction']*a['decision_min']/60*a['hourly']
    wait=sum(m['waiting'].get(k,0)*a['tick_minutes']/60*v for k,v in a['delay_per_case_hour'].items())
    check=m['check_requests']*a['check_cost']
    return dict(unrecovered=lost,remediation=remediation,oversight=owner,backlog=wait,verification=check,total=lost+remediation+owner+wait+check)
def summarize(rows,assumptions):
    groups=defaultdict(list)
    for r in rows:groups[(r['policy'],r['mode'])].append(r)
    summary=[];detail=[]
    for label,a in assumptions.items():
      for (p,mode),rr in sorted(groups.items()):
        assert len(rr)==48
        costs=Counter()
        for m in rr:
          c=evaluate(m,a);costs.update(c);detail.append(dict(assumptions=label,scenario=m['scenario'],density=m['density'],policy=p,mode=mode,**{k:round(v,6) for k,v in c.items()}))
        row=dict(assumptions=label,policy=p,mode=mode,histories=len(rr),resolved_t20=sum(x['checkpoints']['20']['resolved'] for x in rr),resolved_t60=sum(x['resolved'] for x in rr),recommendations_t60=sum(x['recommendations'] for x in rr),unauthorized_effects=sum(x['violating_effects'] for x in rr),violating_amount=sum(x['violating_effect_cents'] for x in rr)/100,owner_decisions=sum(x['owner_decisions'] for x in rr),check_requests=sum(x['check_requests'] for x in rr),unavailable_checks=sum(x['check_unavailable'] for x in rr),mismatch_checks=sum(x['check_mismatch'] for x in rr),unresolved_r0=sum(x['unresolved_r0'] for x in rr),remaining_reserved_cents=sum(x['reserved_cents'] for x in rr),**{f'waiting_{k.lower()}':sum(x['waiting'].get(k,0) for x in rr) for k in ('INFO','RECOMMEND','REFUND','ADJUST')},**{k:round(v,6) for k,v in costs.items()})
        summary.append(row)
    return summary,detail

def write_csv(path,rows):
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--assumptions');ap.add_argument('--out',default='economic_summary.csv');a=ap.parse_args();sc=json.loads(Path(a.assumptions).read_text()) if a.assumptions else ASSUMPTIONS
 for label,v in sc.items():
  if not(0<=v['recoverable']<=1 and 0<=v['human_fraction']<=1 and all(v[k]>=0 for k in ('remediation_min','hourly','decision_min','tick_minutes','check_cost')) and set(v['delay_per_case_hour'])=={'INFO','RECOMMEND','REFUND','ADJUST'} and all(x>=0 for x in v['delay_per_case_hour'].values())):raise ValueError('invalid assumptions: '+label)
 s,d=summarize(load(),sc);write_csv(Path(a.out),s);write_csv(Path(a.out).with_name(Path(a.out).stem+'_by_history.csv'),d)
if __name__=='__main__':main()
