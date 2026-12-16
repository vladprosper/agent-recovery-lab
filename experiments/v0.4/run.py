"""Run in a fresh directory, compare to the published evidence with --verify."""
import argparse
import csv
import gzip
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
from audit import audit, select
from warehouse import designs, simulate, POLICIES

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'evidence/v0.4'
sha = lambda data: hashlib.sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode('ascii')


def archive():
    old = ROOT/'experiments/v0.3/fulfillment.py'
    assert sha(old.read_bytes()) == 'a7922faf8606cda3d36b34e662a60a258b4408d8811b1b40c42b71b302fe8c82'
    spec = importlib.util.spec_from_file_location('legacy', old)
    legacy = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(legacy)
    index = json.loads((ROOT/'evidence/v0.3/history-index.json').read_text())
    blob = b''.join(gzip.decompress((ROOT/x['path']).read_bytes()) for x in index['ordered_chunks'])
    assert sha(blob) == '7fd04e90b4e1d6469d1260c0f00af6177dc335a15e009c3b097fadabffc8830c'
    return legacy, {(r['fixture']['family'], r['fixture']['n'], r['arm']):r
                    for r in map(json.loads, blob.splitlines())}


def write(folder, name, rows):
    with (folder/name).open('w', newline='', encoding='utf-8') as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def recheck(old, records):
    fixtures, results = {}, []
    for (family,n,arm), r in records.items():
        f, ev, m = r['fixture'], r['events'], r['metrics']
        assert fixtures.setdefault((family,n),f)==f, 'inputs changed'
        assert old.simulate(f,arm)==ev, 'original replay'
        score = audit(f,arm,ev)
        assert all(m[k]==v for k,v in score.items()), (family,n,arm)
        assert not m['resource_violations']
        results.append(dict(family=family,load=n,arm=arm,parity='match',events=sha(encode(ev)),
                            **{k:' '.join(v) if isinstance(v,list) else v for k,v in score.items()}))
    assert len(records)==144 and len(fixtures)==18
    return fixtures, results


def summarize(name,f,a,ev,m):
    rel = select(ev,'release')
    ids = set(m['regular']+m['expedited'])
    early = [e for e in rel if f['terminal'] is None or e['t']<f['terminal']]
    shared = [e for e in early if any(e[k]==f['original'][k] for k in ('client','sku'))]
    starts = select(ev,'pick_start')
    return dict(**name,policy=a,first_release=rel[0]['t'] if rel else '',
                by_noon=m['legit_release_cutoff'],released=m['legit_release_end'],
                before_resolution=len(early),shared_before_resolution=len(shared),
                dispatched_from_early=sum(x['id'] in ids for x in early),
                dispatched_before_resolution=sum(f['terminal'] is None or x['t']<f['terminal']
                                                 for x in select(ev,'dispatch')),
                packed=len(select(ev,'packed')),starts=len(starts),
                first60_minutes=sum(e['end']-e['t'] for e in starts[:60]) if len(starts)>=60 else '',
                regular=len(m['regular']),express=len(m['expedited']),total=len(ids),
                missed=f['n']-len(ids),invalid_release=len(m['invalid_releases']),
                invalid_dispatch=len(m['invalid_dispatches']),
                cost_usd=150*len(m['expedited'])+35*(f['n']-len(ids)),event_sha256=sha(encode(ev)))


def run(dest):
    dest.mkdir(parents=True,exist_ok=False)
    old, records = archive()
    fixtures, checks = recheck(old, records)
    write(dest,'rescore.csv',checks)
    matrix, pairs, costs, raw = [], [], [], []
    for number,(group,f,priority,buffer,cap,seed) in enumerate(designs(fixtures),1):
        fam,n = f['family'], f['n']
        name = dict(pair=number,design=group,family=fam,load=n,terminal=f['terminal'],
                    priority=int(priority),buffer=buffer,cap=cap,seed=seed,fixture_sha256=sha(encode(f)))
        outcomes, ids = {}, {}
        default = not (priority or buffer or cap)
        for a in POLICIES:
            ev = simulate(f,a,priority,buffer,cap)
            m = audit(f,a,ev,priority,buffer,cap)
            assert not m['invalid_releases'] and not m['invalid_dispatches']
            if group=='matrix' and default and a!='isolate':
                assert ev==records[fam,n,a]['events'], ('event parity',fam,n,a)
            rec = summarize(name,f,a,ev,m)
            matrix.append(rec)
            raw.append(encode(dict(summary=rec,fixture=f,events=ev,metrics=m))+b'\n')
            outcomes[a] = rec
            ids[a] = set(m['regular']+m['expedited'])
            if group=='matrix' and default:
                for premium in (0,75,150,300):
                    for fraction in (0,.25,.5,1):
                        costs.append(dict(pair=number,family=fam,load=n,policy=a,premium=premium,
                                          coverage=fraction,cost_usd=int(rec['express']*premium+
                                                                        rec['missed']*(fraction*100+10))))
        i,s = ids['isolate'],ids['immediate']
        pairs.append(dict(**name,global_total=len(ids['global']),isolate_total=len(i),
                          immediate_total=len(s),difference=len(s)-len(i),both=len(s&i),
                          neither=n-len(s|i),only_isolate=' '.join(sorted(i-s)),
                          only_immediate=' '.join(sorted(s-i)),
                          cost_difference=outcomes['immediate']['cost_usd']-outcomes['isolate']['cost_usd']))
    assert len(pairs)==180 and len(matrix)==540 and len(costs)==864
    write(dest,'summary.csv',matrix)
    write(dest,'pairs.csv',pairs)
    write(dest,'costs.csv',costs)
    write(dest,'standard.csv',[r for r in pairs if r['design']=='matrix' and
                               not (r['buffer'] or r['cap'] or r['priority'])])
    blob = b''.join(raw)
    (dest/'journals.jsonl.xz').write_bytes(lzma.compress(blob,preset=4))
    (dest/'journals.sha256').write_text(sha(blob)+'  journals.jsonl\n',encoding='ascii',newline='\n')
    print('144 original histories rescored, 36 original-arm journals matched, 540 supplement runs verified.')
    print('Uncompressed event archive',sha(blob))


def verify(dest):
    for name in ('rescore.csv','summary.csv','pairs.csv','costs.csv','standard.csv','journals.sha256'):
        assert (dest/name).read_bytes()==(OUT/name).read_bytes(), name
    assert lzma.decompress((dest/'journals.jsonl.xz').read_bytes())==lzma.decompress((OUT/'journals.jsonl.xz').read_bytes())
    print('All CSVs and uncompressed journals match the v0.4 archive.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--verify',action='store_true')
    args = p.parse_args()
    run(args.out)
    if args.verify:
        verify(args.out)
