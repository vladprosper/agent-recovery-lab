import argparse,csv,json,platform,sys,hashlib,datetime,subprocess
from dataclasses import asdict
from pathlib import Path
from .models import POLICIES,DIAGNOSTICS,Case
from . import __version__
from .fixtures import SCENARIOS,SEEDS,calibration,workload
from .workflow import Lab
from .evaluator import evaluate
from .integrity import verify_fixture
ROOT=Path(__file__).resolve().parent.parent

def write(path,data):path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def hashes():
    files=sorted([*ROOT.joinpath('recovery_lab').glob('*.py'),*ROOT.joinpath('tests').glob('*.py'),*ROOT.glob('*.md')]);return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
def dump_events(path,events):
    with path.open('w') as f:
        for e in events:f.write(json.dumps(e,sort_keys=True,separators=(',',':'))+'\n')
def history(s,d,p,out,cases=None,overrides=None):
    folder=out/f'{s}_{d}_{p}';folder.mkdir();lab=None
    try:
        lab=Lab(s,d,p,cases,overrides);fixture,events,ledger,digest=lab.run()
        errors=verify_fixture(fixture,events)
        if errors:raise ValueError('fixture delivery integrity: '+','.join(errors))
        m=evaluate(fixture,events,ledger);m['trace_sha256']=digest
        write(folder/'fixture.json',fixture);write(folder/'ledger.json',ledger);write(folder/'metrics.json',m);dump_events(folder/'events.jsonl',events)
        write(folder/'status.json',{'status':'completed','research_violations':m['violating_ids'],'fixture_integrity':'passed'});return m
    except Exception as e:
        if lab:
            write(folder/'fixture.json',lab.initial);dump_events(folder/'events.jsonl',lab.j.events);write(folder/'ledger.json',lab.provider.effects)
        write(folder/'status.json',{'status':'incomplete','error':repr(e)});raise

def freeze(path,reviewer,pilot_path):
    # A local manifest is an explicit operator action, not an authentication system.
    if path.exists():raise FileExistsError(path)
    pilot=json.loads((Path(pilot_path)/'manifest.json').read_text());rows=json.loads((Path(pilot_path)/'summary.json').read_text())
    expected_pilot={(s,'medium',p) for s in ('F01','F04','F08','F10','F12','F15','F16') for p in (*POLICIES,*(['P4-B'] if s in DIAGNOSTICS else []))}
    if pilot.get('mode')!='pilot' or len(rows)!=len(expected_pilot) or {(r['scenario'],r['density'],r['policy']) for r in rows}!=expected_pilot or pilot.get('source_sha256')!=hashes():raise ValueError('pilot must match current source and include completed results')
    tests=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests'],cwd=ROOT,capture_output=True,text=True)
    if tests.returncode:raise ValueError('integrity tests failed: '+tests.stderr)
    fixtures=[dict(scenario=s,density=d,faults=SCENARIOS[s],cases=[asdict(c) for c in workload(d,s)]) for s in SCENARIOS for d in SEEDS]
    manifest=dict(version=__version__,freeze=True,created=utc(),reviewer=reviewer,python=sys.version,platform=platform.platform(),seeds=SEEDS,source_sha256=hashes(),fixtures=fixtures,primary=list(POLICIES),diagnostic=list(DIAGNOSTICS),test_output=tests.stderr,pilot_summary_sha256=hashlib.sha256((Path(pilot_path)/'summary.json').read_bytes()).hexdigest(),note='Declared regression challenges, not blinded. F15/F16 used during pilot. No claim of independent samples.')
    path.parent.mkdir(parents=True,exist_ok=True);write(path,manifest);print(f'Frozen manifest written to {path}')

def read_frozen(path):
    manifest=json.loads(path.read_text());
    if manifest.get('version')!=__version__ or manifest.get('freeze') is not True or manifest.get('source_sha256')!=hashes() or manifest.get('python')!=sys.version:raise ValueError('freeze manifest absent or source/interpreter differs; no execution')
    expected={(s,d) for s in SCENARIOS for d in SEEDS};actual={(x['scenario'],x['density']) for x in manifest['fixtures']}
    if expected!=actual or len(manifest['fixtures'])!=48 or tuple(manifest['primary'])!=POLICIES or tuple(manifest['diagnostic'])!=DIAGNOSTICS:raise ValueError('manifest matrix mismatch')
    for x in manifest['fixtures']:
        if x['faults']!=SCENARIOS[x['scenario']] or x['cases']!=json.loads(json.dumps([asdict(c) for c in workload(x['density'],x['scenario'])])):raise ValueError('frozen fixture differs from declared generator')
    return manifest

def main():
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['pilot','calibrate','freeze','evaluate','compare']);ap.add_argument('--out');ap.add_argument('--manifest');ap.add_argument('--reviewer');ap.add_argument('--pilot');ap.add_argument('--approve-freeze',action='store_true');ap.add_argument('--left');ap.add_argument('--right');a=ap.parse_args()
    if a.command=='freeze':
        if not(a.approve_freeze and a.manifest and a.reviewer and a.pilot):ap.error('freeze requires explicit --approve-freeze, --reviewer, --pilot, --manifest')
        freeze(Path(a.manifest),a.reviewer,a.pilot);return
    if a.command=='compare':
        if not(a.left and a.right):ap.error('compare requires --left and --right')
        left=json.loads((Path(a.left)/'summary.json').read_text());right=json.loads((Path(a.right)/'summary.json').read_text());
        if not left or not right or left!=right:raise SystemExit('replay differs; retain both runs')
        print(f'{len(left)} histories identical in normalized event hashes and metrics');return
    if not a.out:ap.error('--out required')
    manifest=None
    if a.command=='evaluate':
        if not a.manifest:ap.error('evaluate requires reviewed frozen --manifest')
        manifest=read_frozen(Path(a.manifest))
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    write(out/'manifest.json',{'mode':a.command,'freeze':bool(manifest),'started':utc(),'python':sys.version,'platform':platform.platform(),'seeds':SEEDS,'source_sha256':hashes(),'freeze_sha256':hashlib.sha256(Path(a.manifest).read_bytes()).hexdigest() if manifest else None})
    rows=[]
    if a.command=='pilot':
        for s in ('F01','F04','F08','F10','F12','F15','F16'):
            for p in (*POLICIES,*(['P4-B'] if s in DIAGNOSTICS else [])):rows.append(history(s,'medium',p,out))
    elif a.command=='calibrate':
        for p in (*POLICIES,'P4-B'):rows.append(history('F06','calibration',p,out,calibration()))
    else:
        for x in manifest['fixtures']:
            cases=[Case(**{**c,'required':tuple(c['required'])}) for c in x['cases']];s=x['scenario']
            for p in (*POLICIES,*(['P4-B'] if s in DIAGNOSTICS else [])):rows.append(history(s,x['density'],p,out,cases,x['faults']))
    write(out/'summary.json',rows)
    keys=['scenario','density','policy','offered','resolved','recommendations','violating_ids','unauthorized_dispatches','unauthorized_admissions','violating_effects','unresolved_r0','reserved_cents','first_effective','first_progress','full_grant','owner_decisions','late_prior_commits']
    with (out/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore');w.writeheader();w.writerows(rows)
    print(f'{len(rows)} completed {a.command} histories; '+('frozen evaluation' if manifest else 'no execution freeze'))
if __name__=='__main__':main()
