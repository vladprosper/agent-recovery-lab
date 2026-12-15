"""Paired, focused extension. Preserve baseline; no hidden retries. All modes use identical fixtures."""
import argparse, json, hashlib, csv, sys, platform, datetime
from pathlib import Path
from collections import Counter
from recovery_lab.models import Case
from recovery_lab.workflow import Lab
from recovery_lab.evaluator import evaluate
from recovery_lab.integrity import verify_fixture
from extension import ExtensionLab, MODES
ROOT=Path(__file__).parent
# Full frozen set, with P2 and P4-A matched. Baseline cached rows re-executed once and checked against original.
MODIFIED=MODES[1:]
POLICIES=('P2','P4-A')
def dump(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def filehashes():return {str(p.relative_to(ROOT)):digest(p) for p in sorted([*ROOT.glob('*.py'),*ROOT.joinpath('recovery_lab').glob('*.py'),*ROOT.joinpath('tests').glob('*.py'),*ROOT.glob('*.md'),ROOT/'baseline_frozen.json',ROOT/'baseline_metrics.json'])}
def waiting(f,events,invalid_ids=()):
    """Unfinished case-ticks by action, including recommendation opportunities separately; one snapshot per tick.
    A failed or rejected case remains unresolved. Retrospectively exclude invalid completions from backlog reduction; this is not a decision-time signal or necessarily avoidable delay."""
    classes={c['id']:c['action'] for c in f['cases']}; counts=Counter()
    for e in events:
        if e['kind']!='snapshot' or e['tick']>=f['horizon']:continue
        for cid,status in e['statuses'].items():
            if status!='NOT_OFFERED' and (status not in ('RESOLVED','RECOMMENDED') or cid in invalid_ids):counts[classes[cid]]+=1
    return dict(counts)
def stats(f,events,m):
    c=Counter(e['result'] for e in events if e['kind']=='verification_result'); req=sum(e['kind']=='verification_request' for e in events)
    return dict(check_requests=req,check_match=c['MATCH'],check_mismatch=c['MISMATCH'],check_unavailable=c['UNAVAILABLE'],check_cancelled=sum(e['kind']=='verification_cancelled' for e in events),check_wait_ticks=sum(e['wait_ticks'] for e in events if e['kind']=='verification_result'),waiting=waiting(f,events,set(m['violations'])))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',required=True);ap.add_argument('--subset',action='store_true');ap.add_argument('--repeat',action='store_true');ap.add_argument('--missing-from');ap.add_argument('--start',type=int,default=0);ap.add_argument('--limit',type=int,default=9999);a=ap.parse_args()
    frozen=json.loads((ROOT/'baseline_frozen.json').read_text()); baseline={(m['scenario'],m['density'],m['policy']):m for m in json.loads((ROOT/'baseline_metrics.json').read_text())};out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    dump(out/'manifest.json',dict(created=datetime.datetime.now(datetime.timezone.utc).isoformat(),source=filehashes(),python=sys.version,platform=platform.platform(),frozen_sha=digest(ROOT/'baseline_frozen.json'),mode='pilot' if a.subset else 'full',policies=POLICIES,conditions=MODES,repeat=a.repeat,not_blind=True))
    rows=[]; index=0
    for x in frozen['fixtures']:
        s,d=x['scenario'],x['density']
        if a.subset and not(s in ('F01','F06','F10','F15','F16') and d=='medium'):continue
        cases=[Case(**{**c,'required':tuple(c['required'])}) for c in x['cases']]
        for p in POLICIES:
            for mode in MODES:
                name=f'{s}_{d}_{p}_{mode}'
                if a.missing_from:
                    prior=Path(a.missing_from)/name/'status.json'
                    if prior.exists() and json.loads(prior.read_text())['status']=='completed':continue
                idx=index;index+=1
                if not a.start<=idx<a.start+a.limit:continue
                lab=Lab(s,d,p,cases,x['faults']) if mode=='cached' else ExtensionLab(s,d,p,cases,x['faults'],mode=mode)
                folder=out/f'{s}_{d}_{p}_{mode}';folder.mkdir()
                try:
                    f,ev,ledger,sha=lab.run();errors=verify_fixture(f,ev);assert not errors,errors
                    m=evaluate(f,ev,ledger);m['trace_sha256']=sha
                    if mode=='cached':assert m==baseline[(s,d,p)],(s,d,p,'cached mismatch')
                    m.update(mode=mode,**stats(f,ev,m));rows.append(m)
                    dump(folder/'metrics.json',m);dump(folder/'fixture.json',f);dump(folder/'ledger.json',ledger)
                    # Journals compressed on disk to preserve raw evidence with bounded size.
                    import gzip
                    with gzip.open(folder/'events.jsonl.gz','wt',compresslevel=1) as z:
                        for e in ev:z.write(json.dumps(e,sort_keys=True,separators=(',',':'))+'\n')
                    dump(folder/'status.json',{'status':'completed','fixture_integrity':'passed'})
                except Exception as e:
                    dump(folder/'status.json',{'status':'incomplete','error':repr(e)});raise
    dump(out/'summary.json',rows);print(len(rows),'completed',flush=True)
if __name__=='__main__':main()
