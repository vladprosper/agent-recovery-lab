"""Rebuild P1/P3 backlog metrics from original frozen evaluation; no new simulation."""
import argparse,json,hashlib
from pathlib import Path
from run_extension import waiting
ROOT=Path(__file__).parent
ap=argparse.ArgumentParser();ap.add_argument('baseline_main',help='Path to extracted frozen evaluation runs/main_01');ap.add_argument('--out',default='baseline_backlog_recomputed.json');a=ap.parse_args()
base=Path(a.baseline_main);extra=[]
for m in json.loads((ROOT/'baseline_metrics.json').read_text()):
 if m['policy'] not in ('P1','P3'):continue
 d=base/f"{m['scenario']}_{m['density']}_{m['policy']}";f=json.loads((d/'fixture.json').read_text());ev=[json.loads(l) for l in (d/'events.jsonl').open()]
 assert hashlib.sha256(json.dumps(ev,sort_keys=True,separators=(',',':')).encode()).hexdigest()==m['trace_sha256']
 m.update(mode='cached',check_requests=0,check_match=0,check_mismatch=0,check_unavailable=0,check_cancelled=0,check_wait_ticks=0,waiting=waiting(f,ev,set(m['violations'])));extra.append(m)
assert len(extra)==96
assert extra==json.loads((ROOT/'baseline_P1_P3_metrics_with_waiting.json').read_text())
Path(a.out).write_text(json.dumps(extra,sort_keys=True,indent=2));print('96 baseline trace hashes and backlog calculations matched.')
