"""Verify completed artifacts, coverage and source-fence admission linkage."""
import json, hashlib,gzip
from pathlib import Path
from collections import Counter
from recovery_lab.models import FIN
from run_extension import waiting
ROOT=Path(__file__).parent

def collect():
    groups=[ROOT/'main_01',*sorted(ROOT.glob('continuation_*'))]; rows=[]; checked=0; admissions=0
    for group in groups:
        for status in sorted(group.glob('*/status.json')):
            if json.loads(status.read_text())['status']!='completed':continue
            d=status.parent;m=json.loads((d/'metrics.json').read_text());rows.append(m)
            if not m['mode'].startswith('fence'):continue
            ev=[json.loads(s) for s in gzip.open(d/'events.jsonl.gz','rt')]; f=json.loads((d/'fixture.json').read_text());known={c['id']:c for c in f['cases']}
            # Track version and approval truth independently of check result, and link every admission to a matching check at that tick.
            versions={c:1 for c in known};ents={c:True for c in known};apps=ents.copy();obs={};matches={};requests=Counter()
            for e in ev:
                k=e['kind'];c=e.get('case');t=e['tick']
                if k=='resource_change':versions[c]=e['version'];ents[c]=e['entitlement']
                elif k=='approval_change':apps[c]=e['approved']
                elif k=='observation':obs[e['key']]=e
                elif k=='verification_request':requests[c]+=1
                elif k=='verification_result' and e['result']=='MATCH':
                    assert ents[c] and apps[c] and obs['entitlement:'+c]['version']==versions[c] and obs['approval:'+c]['value']==apps[c], (d,c,t)
                    assert requests[c]>0
                    if m['mode']=='fence_delay':assert e['wait_ticks']>=2
                    if m['mode']=='fence_outage':assert not 7<=t<30
                    matches[(t,c)]=e['seq']
                elif k=='admission':assert matches.get((t,c),10**12)<e['seq'],(d,c,t);admissions+=1
            checked+=1
    ids=lambda x:(x['scenario'],x['density'],x['policy'],x['mode']);by={ids(r):r for r in rows}
    assert len(by)==len(rows)==480
    assert len([x for x in by if x[3]=='cached'])==96
    assert sorted(rows,key=ids)==json.loads((ROOT/'extension_metrics.json').read_text())
    rep=json.loads((ROOT/'replay_subset/summary.json').read_text());assert len(rep)==50 and all(by[ids(x)]==x for x in rep)
    print(f'480 completed histories, 50 exact repeats; {checked} fence histories, {admissions} new financial admissions linked to matching source verification at admission tick.')
if __name__=='__main__':collect()
