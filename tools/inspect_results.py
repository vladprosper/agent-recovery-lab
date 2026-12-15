"""Print archived fulfillment result rows and optional selected-order event trace."""
import argparse,csv,gzip,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; E=ROOT/"evidence/v0.3"
def rows(family,load):
    with (E/"summary.csv").open() as f:
        return [r for r in csv.DictReader(f) if r["family"]==family and int(r["load"])==load]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--family",default="late_reconciliation");p.add_argument("--load",type=int,default=60);p.add_argument("--trace",action="store_true")
    a=p.parse_args(); rr=rows(a.family,a.load)
    if not rr:p.error("fixture not found")
    print(a.family,a.load,"new orders; legitimate dispatch, not delivery")
    print("arm        release_cutoff regular expedite total invalid_dispatch grants requests")
    for r in rr:
        print(f"{r['arm']:11} {int(r['released_by_cutoff']):14} {int(r['regular']):7} {int(r['expedited']):8} {int(r['regular'])+int(r['expedited']):5} {int(r['invalid_dispatches']):16} {int(r['owner_decisions']):6} {int(r['source_requests']):8}")
    if a.trace:
        idx=json.loads((E/"history-index.json").read_text())
        chunk=next(i for i in idx["ordered_chunks"] if i["family"]==a.family and i["load"]==a.load)
        for line in gzip.decompress((ROOT/chunk["path"]).read_bytes()).splitlines():
            h=json.loads(line)
            if h["arm"] not in ("cached","short","immediate","global"):continue
            print("\n",h["arm"],"selected trace (R0,O002,O003 and grants)")
            for e in h["events"]:
                if e.get("id") in ("R0","O002","O003") or e["k"]=="owner_grant":
                    print(json.dumps(e,sort_keys=True))
if __name__=="__main__":main()
